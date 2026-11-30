extends Control

const DESIGN_SIZE := Vector2i(1280, 720)


func _ready() -> void:
    var window := get_window()
    window.content_scale_size = DESIGN_SIZE
    window.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
    window.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
    window.size = Vector2i(Vector2(DESIGN_SIZE) * DisplayServer.screen_get_max_scale())
