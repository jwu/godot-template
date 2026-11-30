extends GdUnitTestSuite


func test_main_scene_loads() -> void:
    var scene_path: String = ProjectSettings.get_setting("application/run/main_scene")
    var scene := load(scene_path) as PackedScene
    assert_object(scene).is_not_null()
    if scene == null:
        return

    var root := auto_free(scene.instantiate()) as Control
    assert_object(root).is_not_null()
