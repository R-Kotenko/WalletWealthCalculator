import json
import os
from utils.utils import log


DATA_DIR = "data"
SCHEMA_FILE = os.path.join(DATA_DIR, "JsonExample.json")
INPUT_FILE = os.path.join(DATA_DIR, "input.json")
OUTPUT_FILE = os.path.join(DATA_DIR, "input_sorted_commented.yaml")


def load_json(file_path):
    log.info(f"[INFO] Завантаження {file_path}...")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            log.info(f"[INFO] Файл {file_path} успішно завантажено.")
            return data
    except Exception as e:
        log.error(f"[ERROR] Не вдалося завантажити {file_path}: {e}")
        return None


def is_json_string(s: str) -> bool:
    if not isinstance(s, str):
        return False
    try:
        json.loads(s)
        return True
    except Exception:
        return False


def parse_json_string(s: str):
    try:
        return json.loads(s)
    except Exception as e:
        log.warning(f"[WARN] Не вдалося розпарсити рядок як JSON: {e}")
        return s


def generate_yaml(schema, data, path="root"):
    log.debug(f"[DEBUG] Enter generate_yaml: path='{path}', type(schema)={type(schema)}, type(data)={type(data)}")
    result = {}
    comments = {}

    if isinstance(schema, dict):
        data = data if isinstance(data, dict) else {}
        for key, val in schema.items():
            current_path = f"{path}.{key}"
            value = data.get(key, None)

            if key not in data:
                result[key] = None
                comments[key] = "ключ/значення не передавалось"
                log.debug(f"[WARN] Відсутній ключ '{current_path}'")
                continue

            if value is None:
                result[key] = None
                comments[key] = "Null"
                log.debug(f"[WARN] Ключ '{current_path}' = None")
                continue

            if isinstance(value, str) and is_json_string(value):
                parsed = parse_json_string(value)
                log.debug(f"[DEBUG] path='{current_path}' parsed JSON type={type(parsed)}")
                sub_res, sub_com = generate_yaml(val if isinstance(val, dict) else {}, parsed, current_path)
                result[key] = sub_res
                comments[key] = sub_com
                continue

            if isinstance(value, dict) and isinstance(val, dict):
                sub_res, sub_com = generate_yaml(val, value, current_path)
                result[key] = sub_res
                comments[key] = sub_com
                continue

            if isinstance(value, list) and isinstance(val, list) and len(val) > 0:
                sub_list = []
                sub_comments = []
                for i, item in enumerate(value):
                    sub_res, sub_com = generate_yaml(val[0], item, f"{current_path}[{i}]")
                    sub_list.append(sub_res)
                    sub_comments.append(sub_com)
                result[key] = sub_list
                comments[key] = sub_comments
                continue

            if not isinstance(value, type(val)):
                result[key] = value
                comments[key] = f"тип не збігається (очікувано {type(val).__name__})"
                log.warning(f"[WARN] Тип ключа '{current_path}' не збігається. Очікувано {type(val).__name__}, отримано {type(value).__name__}")
            else:
                result[key] = value

        for key in data:
            if key not in schema:
                result[key] = data[key]
                comments[key] = "зайвий ключ"
                log.warning(f"[WARN] Зайвий ключ '{path}.{key}'")

    elif isinstance(schema, list):
        if isinstance(data, list):
            result = []
            sub_comments = []
            for i, item in enumerate(data):
                sub_res, sub_com = generate_yaml(schema[0], item, f"{path}[{i}]")
                result.append(sub_res)
                sub_comments.append(sub_com)
            comments = sub_comments
        else:
            result = []
            comments = "очікувався list"
            log.warning(f"[WARN] {path} очікувався як list, але отримано {type(data).__name__}")
    else:
        result = data
        comments = None

    log.debug(f"[DEBUG] Exit generate_yaml: path='{path}', result_keys={list(result.keys()) if isinstance(result, dict) else result}, comments_keys={list(comments.keys()) if isinstance(comments, dict) else comments}")
    return result, comments


def dump_yaml_with_comments(yaml_dict, comments_dict, indent=0):
    lines = []
    prefix = "  " * indent

    if isinstance(yaml_dict, dict):
        for key, value in yaml_dict.items():
            comment = comments_dict.get(key) if isinstance(comments_dict, dict) else None
            if isinstance(value, dict):
                if comment:
                    lines.append(f"{prefix}# {comment}")
                lines.append(f"{prefix}{key}:")
                sub_lines = dump_yaml_with_comments(value, comment if isinstance(comment, dict) else {}, indent + 1)
                lines.extend(sub_lines)
            elif isinstance(value, list):
                if comment and not all(isinstance(c, dict) for c in comment):
                    lines.append(f"{prefix}# {comment}")
                lines.append(f"{prefix}{key}:")
                for i, item in enumerate(value):
                    sub_comment = comment[i] if isinstance(comment, list) and i < len(comment) else None
                    if isinstance(item, dict):
                        if sub_comment and isinstance(sub_comment, dict):
                            pass
                        elif sub_comment:
                            lines.append(f"{prefix}  # {sub_comment}")
                        lines.append(f"{prefix}  -")
                        lines.extend(dump_yaml_with_comments(item, sub_comment if isinstance(sub_comment, dict) else {}, indent + 2))
                    else:
                        val_repr = "null" if item is None else item
                        line = f"{prefix}  - {val_repr}"
                        if sub_comment and isinstance(sub_comment, str):
                            line += f"  # {sub_comment}"
                        lines.append(line)
            else:
                val_repr = "null" if value is None else value
                line = f"{prefix}{key}: {val_repr}"
                if comment and isinstance(comment, str):
                    line += f"  # {comment}"
                lines.append(line)
    else:
        lines.append(f"{prefix}{yaml_dict}")

    return lines


def main():
    log.info("[INFO] Старт утиліти генерації YAML з коментарями")

    schema = load_json(SCHEMA_FILE)
    data = load_json(INPUT_FILE)
    if not schema or not data:
        log.error("[ERROR] Завантаження файлів не вдалося. Генерація зупинена.")
        return

    log.info("[INFO] Генерація структури YAML...")
    yaml_dict, comments_dict = generate_yaml(schema, data)

    os.makedirs(DATA_DIR, exist_ok=True)
    log.info(f"[INFO] Запис файлу {OUTPUT_FILE}...")
    yaml_lines = dump_yaml_with_comments(yaml_dict, comments_dict)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for line in yaml_lines:
            f.write(line + "\n")

    log.info(f"[INFO] Файл з коментарями згенеровано: {OUTPUT_FILE}")
    log.info("[INFO] Завершено роботу утиліти")


if __name__ == "__main__":
    main()

