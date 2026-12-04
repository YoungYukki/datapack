import questionary, shutil, hashlib
from pathlib import Path
from utils.store import STORE
from utils.io import (
    read_json,
)
from utils import (
    console,
    pick_datapack,
    pick_draft,
)


def main():
    draft_path = pick_draft()
    datapack_directory = pick_datapack()
    data_path = Path("pack") / "data"
    datapack_data_path = datapack_directory / "data"
    # 选择namespace;如果默认namespace在选项里面就抬到首位;如果没有设置namespace就设置默认选项
    namespaces = [namespace.name for namespace in data_path.glob("*")]
    if STORE.DEFAULT.NAMESPACE in namespaces:
        namespaces.remove(STORE.DEFAULT.NAMESPACE)
        namespaces.insert(0, STORE.DEFAULT.NAMESPACE)
    namespace = questionary.select("选择namespce", choices=namespaces).ask()
    if not STORE.DEFAULT.NAMESPACE:
        STORE.DEFAULT.update("namespace", namespace)
    # 配方出目录
    recipe_dir: Path = data_path / namespace / "recipe"
    if not copy(draft_path, recipe_dir):
        return None
    datapack_recipe_dir = datapack_data_path / namespace / "recipe"
    if not datapack_copy(draft_path, datapack_recipe_dir, True):
        return None
    # commit(recipe_dir.name)


def copy(draft_path: Path, recipe_dir: Path, is_copy=False):
    # 读取draft
    draft: dict = read_json(draft_path)
    # 新建文件名
    suffix = draft_path.suffix
    with open(draft_path, "rb") as f:
        sha256 = hashlib.file_digest(f, "sha256").hexdigest()
    name = sha256 + suffix
    recipe_path: Path = recipe_dir / draft.get("type")[10:] / name
    console.info(f"{draft_path} => {recipe_path}")
    if recipe_path == draft_path:
        console.danger("相同的路径")
        return None
    if recipe_path.exists():
        console.danger("已经存在")
        draft_path.unlink()
        return None
    if not recipe_path.parent.exists():
        console.warning(f"{recipe_path.parent}不存在")
        recipe_path.parent.mkdir(parents=True, exist_ok=True)
    if not recipe_path.parent.exists():
        console.danger(f"{recipe_path.parent}不存在")
        return None
    console.success(f"{recipe_path.parent}已经创建")
    if not is_copy:
        is_copy = questionary.confirm("确定复制?").ask()
    if not is_copy:
        console.danger("取消移动")
        return None
    shutil.copy(draft_path, recipe_path)
    if not recipe_path.exists():
        console.danger("复制失败")
        return None
    console.success("复制成功")
    return True


def datapack_copy(draft_path: Path, *args):
    copy(draft_path, *args)
    draft_path.unlink(draft_path)
