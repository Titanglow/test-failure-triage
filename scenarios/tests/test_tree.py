from sut.tree import config_tree_depth


def test_config_tree_depth():
    assert config_tree_depth(500) == 501
