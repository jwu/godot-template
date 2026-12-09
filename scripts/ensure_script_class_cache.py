"""启动场景前校验并按需重建 Godot 脚本类缓存。"""

import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata


GAME = Path("game")
CACHE_NAME = "global_script_class_cache.cfg"
GODOT_ERROR = re.compile(r"^(?:SCRIPT )?ERROR:", re.MULTILINE)
APPLICATION_SECTION = re.compile(r"^\[application\][ \t]*\n(.*?)(?=^\[|\Z)", re.MULTILINE | re.DOTALL)

# GDScript 也允许在字符串、注释、成员访问和 NodePath 中出现 class_name。
SCRIPT_TOKEN = re.compile(
    r'(?P<triple>"""|\'\'\')(?:\\[\s\S]|(?!(?P=triple))[^\\])*(?P=triple)'
    r'''|(?P<quote>["'])(?:\\[\s\S]|(?!(?P=quote))[^\\\n])*(?P=quote)'''
    r"|#[^\n]*"
    r"|[.$%/](?:[ \t\n]|\\\n)*class_name\b"
    r"|(?<!\w)class_name(?:[ \t]|\\\n)+(?P<name>[^\s:;#]+)"
)
CACHE_LIST = re.compile(r"\s*list\s*=\s*(\[.*\])\s*", re.DOTALL)
CACHE_STRING = re.compile(r'&?("(?:\\.|[^"\\])*")')
# Godot 4.7.2-stable core/object/script_language.cpp，ScriptServer::init_languages。
REQUIRED_CLASS_FIELDS = {"base", "class", "is_abstract", "is_tool", "language", "path"}
VISIBLE_PROJECT_DATA = re.compile(
    r"^[ \t]*config/use_hidden_project_data_directory[ \t]*=[ \t]*false[ \t]*(?:;[^\n]*)?$", re.MULTILINE,
)
FILENAME_PART = re.compile(r"[0-9]+|.", re.DOTALL)
SKIP_CACHE_OPTIONS = {
    "--import", "--version", "-h", "--help", "-e", "--editor",
    "-p", "--project-manager", "--path", "--main-pack",
}


def project_data_dir(game):
    # Godot 4.7.2-stable core/config/project_settings.cpp，ProjectSettings::setup。
    try:
        settings = (game / "project.godot").read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return game / ".godot"
    application = APPLICATION_SECTION.search(settings)
    if application and VISIBLE_PROJECT_DATA.search(application[1]):
        return game / "godot"
    return game / ".godot"


def filename_order(entry):
    # Godot 4.7.2-stable core/string/ustring.cpp，String::filenocasecmp_to。
    name = entry.name
    leading_underscores = len(name) - len(name.lstrip("_"))
    key = [(1, "")] * leading_underscores
    for part in FILENAME_PART.findall(name[leading_underscores:]):
        if part[0] in "0123456789":
            digits = part.lstrip("0")
            key.append((2, len(digits), digits))
        elif part == "." and len(key) == leading_underscores:
            key.append((0, part))
        else:
            key.append((3, part.upper()))
    return key


def script_paths(directory, project_data, ancestors):
    # Godot 4.7.2-stable editor/file_system/editor_file_system.cpp，_scan_new_dir、
    # _should_skip_directory 和 _first_scan_process_scripts。跳过点开头的文件和目录，
    # 剪枝工程数据目录、嵌套工程和含 .gdignore 的子目录。先处理子目录，再处理文件。
    info = directory.stat()
    identity = (info.st_dev, info.st_ino)
    if identity in ancestors:
        return  # 避免符号链接回到祖先目录。
    ancestors = ancestors | {identity}
    folders, scripts = [], []
    with os.scandir(directory) as entries:
        for entry in entries:
            if entry.name.startswith("."):
                continue
            if entry.is_dir():
                path = Path(entry.path)
                if path == project_data or (path / "project.godot").is_file() or (path / ".gdignore").is_file():
                    continue
                folders.append(entry)
            elif entry.name.lower().endswith(".gd") and entry.is_file():
                scripts.append(entry)
    for child in sorted(folders, key=filename_order):
        yield from script_paths(Path(child.path), project_data, ancestors)
    for script in sorted(scripts, key=filename_order):
        yield Path(script.path)


def declared_classes(game=GAME, project_data=None):
    project_data = project_data if project_data is not None else project_data_dir(game)
    declarations = {}
    for script in script_paths(game, project_data, set()):
        source = script.read_text(encoding="utf-8-sig")
        if "class_name" not in source:
            continue
        for token in SCRIPT_TOKEN.finditer(source):
            name = token["name"]
            if name and name.isidentifier():
                path = script.relative_to(game).as_posix()
                if sys.platform == "darwin":
                    # Godot 4.7.2-stable platform/macos/dir_access_macos.mm，fix_unicode_name。
                    path = unicodedata.normalize("NFC", path)
                # Godot 注册同名全局类时使用后扫描到的路径，包括符号链接别名。
                declarations[name] = f"res://{path}"
                break
    return set(declarations.items())


def read_cached_classes(cache):
    try:
        payload = CACHE_LIST.fullmatch(cache.read_text(encoding="utf-8"))
        if payload is None:
            return None
        # Godot 的缓存数组用 &"..." 序列化 StringName。
        cached_classes = json.loads(CACHE_STRING.sub(r"\1", payload[1]))
    except (FileNotFoundError, ValueError):
        return None
    entries = {}
    for entry in cached_classes:
        if not isinstance(entry, dict) or not REQUIRED_CLASS_FIELDS <= entry.keys():
            return None
        name, path = entry["class"], entry["path"]
        if not isinstance(name, str) or not name.isidentifier():
            return None
        if not isinstance(path, str) or not path.startswith("res://"):
            return None
        # ScriptServer::add_global_class 以类名注册，后出现的路径覆盖此前路径。
        entries[name] = path
    return set(entries.items())


def refresh_cache():
    command = [os.environ.get("GODOT_BIN") or "godot", "--headless", "--path", str(GAME), "--import", "--quiet"]
    try:
        project_data = project_data_dir(GAME)
        cache = project_data / CACHE_NAME
        cached_classes = read_cached_classes(cache)
        if cached_classes is not None and declared_classes(GAME, project_data) <= cached_classes:
            return 0
        # 同一检出只启动一次自动导入。目录锁无需在工程内写入锁文件。
        descriptor = os.open(GAME, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            project_data = project_data_dir(GAME)
            cache = project_data / CACHE_NAME
            declarations = declared_classes(GAME, project_data)
            cached_classes = read_cached_classes(cache)
            if cached_classes is None:
                # Godot 会在文件扫描前读取旧缓存。移走损坏的文件，避免它报告解析错误。
                cache.unlink(missing_ok=True)
            elif declarations <= cached_classes:
                return 0
            print("Godot script class cache is missing or stale. Rebuilding...", flush=True)
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if result.returncode != 0:
                failure = f"Godot import failed (exit code {result.returncode})."
            elif GODOT_ERROR.search(result.stdout):
                failure = "Godot reported errors during import."
            elif (updated_classes := read_cached_classes(cache)) is None or not declarations <= updated_classes:
                failure = "Godot import left the script class cache missing or stale."
            else:
                return 0
            sys.stderr.write(result.stdout)
            raise ValueError(failure)
        finally:
            os.close(descriptor)
    except (OSError, ValueError) as error:
        print(f"{error} Check the output and rerun `just import`.", file=sys.stderr)
        return 1


def main(arguments):
    # 这些模式不从当前工程直接运行场景。分隔符后的参数只传给游戏。
    for argument in arguments:
        if argument in ("--", "++"):
            break
        if argument in SKIP_CACHE_OPTIONS:
            return 0
    return refresh_cache()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
