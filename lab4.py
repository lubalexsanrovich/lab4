import time
import io

"""====ДЕСЕРИАЛИЗАЦИЯ YAML => PYTHON===="""

def token(file):                    #ТОКЕНИЗАЦИЯ 
    lines = file.readlines()
    tokens = []

    for line in lines:
        line = line.rstrip("\n\r")
        if not line:
            continue
        indent = 0
        for char in line:
            if char == ' ':
                indent += 1
            else:
                break


        content = line[indent:]

        if content[0] == '-':
            content = content[2:].strip()
            if ':' in content:
                key, val = content.split(':', 1)
                if val:
                    tokens.append(("LIST_ITEM_KEY_VALUE", indent, (key.strip(), val.strip())))
                else:
                    tokens.append(("LIST_ITEM_KEY", indent, key))
            else:
                tokens.append(('LIST_ITEM', indent, content))


        elif ':' in content:
            key, value = content.split(':', 1)
            key = key.strip()
            value = value.strip()
            if value:
                tokens.append(('KEY_VALUE', indent, (key, value)))
            else:
                tokens.append(("KEY", indent, key))
        else:
            tokens.append(("VALUE", indent, content))
        
    return tokens
    

def parse_value(value_str):              #ПАРСИНГ VALUE
    value_str = value_str.strip()
    if (value_str[0] == '"' and value_str[-1] == '"') or (value_str[0] == "'" and value_str[-1] == "'"):
        return value_str[1:-1]
    else:
        return value_str


def parse_sequence(tokens, start_index, current_indent):    #ПАРСИНГ SEQUENCE
    result = []
    current_index = start_index

    while current_index < len(tokens):
        token_type, indent, value = tokens[current_index]
        if indent < current_indent:
            break
        if indent > current_indent:
            current_index += 1
            continue
        if token_type == "LIST_ITEM":
            current_index += 1

            if current_index < len(tokens):
                next_token = tokens[current_index]
                next_type, next_indent, next_value = next_token

                if next_indent > current_indent:
                    if next_type == 'LIST_ITEM':
                        nested_seq, current_index = parse_sequence(tokens, current_index, next_indent)
                        result.append(nested_seq)
                    else:
                        nested_map, current_index = parse_map(tokens, current_index, next_indent)
                        result.append(nested_map)
                else:
                    result.append(parse_value(value))
            else:
                result.append(parse_value(value))
        elif token_type == "LIST_ITEM_KEY_VALUE":
            d = {}
            key, val = value
            d[key] = parse_value(val)
            current_index += 1

            while current_index < len(tokens) and tokens[current_index][1] > current_indent:
                next_type, next_indent, next_value = tokens[current_index]

                if next_type == "KEY_VALUE":
                    k, v = next_value
                    d[k] = parse_value(v)
                    current_index += 1
                elif next_type == "KEY":
                    k = next_value
                    current_index += 1
                    if current_index < len(tokens) and tokens[current_index][1] > next_indent:
                        if tokens[current_index][0] in ("LIST_ITEM", "LIST_ITEM_KEY_VALUE"):
                            seq, current_index = parse_sequence(tokens, current_index, tokens[current_index][1])
                            d[k] = seq
                        else:
                            mp, current_index = parse_map(tokens, current_index, tokens[current_index][1])
                            d[k] = mp
                    else:
                        d[k] = None
                elif next_type in ("LIST_ITEM", "LIST_ITEM_KEY_VALUE"):
                    seq, current_index = parse_sequence(tokens, current_index, next_indent)

                    d.setdefault("_items", []).extend(seq)
                else:
                    current_index += 1
            result.append(d)
        elif token_type == "LIST_ITEM_KEY":
            d = {}
            key = value
            current_index += 1
            # while current_index < len(tokens) and tokens[current_index][1] > current_indent:
            #     next_type, next_indent, next_value = tokens[current_index]
            #     newd = {}
            #     if next_type == "KEY_VALUE":
            #         k, v = next_value
            #         newd[k] = parse_value(v)
            #         current_index += 1
            #     elif next_type == "KEY":
            #         k = next_value
            #         current_index += 1
            #         if current_index < len(tokens) and tokens[current_index][1] > next_indent:
            #             if tokens[current_index][0] in ("LIST_ITEM", "LIST_ITEM_KEY_VALUE"):
            #                 seq, current_index = parse_sequence(tokens, current_index, tokens[current_index][1])
            #                 newd[k] = seq
            #             else:
            #                 mp, current_index = parse_map(tokens, current_index, tokens[current_index][1])
            #                 newd[k] = mp
            #         else:
            #             newd[k] = None
            #     elif next_type in ("LIST_ITEM", "LIST_ITEM_KEY_VALUE"):
            #         seq, current_index = parse_sequence(tokens, current_index, next_indent)

            #         newd.setdefault("_items", []).extend(seq)
            #     else:
            #         current_index += 1
            # d[key] = newd
            if current_index < len(tokens) and tokens[current_index][1] > current_indent:
                # Парсим вложенную структуру как map
                nested_map, current_index = parse_map(tokens, current_index, tokens[current_index][1])
                d[key] = nested_map
            else:
                d[key] = None
                
            # Обрабатываем остальные ключи на том же уровне (если есть)
            # В данном случае их не должно быть, так как subject становится вложенным словарем
            result.append(d)
            result.append(d)
        else:
            print('not expected here')
            return 0

    return result, current_index

def parse_map(tokens, start_index, current_indent):     #ПАРСИНГ MAP
    result = {}
    current_index = start_index

    while current_index < len(tokens):
        token_type, indent, value = tokens[current_index]

        if indent < current_indent:
            break

        if indent > current_indent:
            current_index += 1
            continue

        if token_type == "KEY":
            key = value 
            current_index += 1

            if current_index < len(tokens):
                next_token = tokens[current_index]
                next_type, next_indent, next_value = next_token
                if next_indent > current_indent:
                    if next_type in ("LIST_ITEM", "LIST_ITEM_KEY_VALUE"):
                        seq_r, current_index = parse_sequence(tokens, current_index, next_indent)
                        result[key] = seq_r
                    else:
                        map_r, current_index = parse_map(tokens, current_index, next_indent)
                        result[key] = map_r
                else:
                    result[key] = None
            else:
                result[key] = None
        elif token_type == "KEY_VALUE":
            key, val_s = value
            result[key] = parse_value(val_s)
            current_index += 1
        elif token_type == 'LIST_ITEM':
            print('not expected here')
            return 0
        else:
            break
    return result, current_index

def parse_yaml(file):               #СБОРОЧКА 
    tokens = token(file)
    if not tokens:
        return {}
    first_token = tokens[0]
    first_type, first_indent, first_value = first_token
    if first_type == 'LIST_ITEM':
        result, _ = parse_sequence(tokens, 0, first_indent)
        return result
    else:
        result, _ = parse_map(tokens, 0, first_indent)
        return result

def to_json(obj, indent=0):      #СЕРИАЛИЗАЦИЯ PYTHON => JSON
    space = '  ' * indent

    if isinstance(obj, dict):
        if not obj:
            return '{}'

        lines = ['{']
        items = list(obj.items())

        for i in range(len(items)):
            key, value = items[i]
            comma = ',' if i < len(items) - 1 else ''
            lines.append(
                '  ' * (indent + 1) +
                f'"{key}": {to_json(value, indent + 1)}' +
                comma
            )

        lines.append(space + '}')
        return '\n'.join(lines)

    if isinstance(obj, list):
        if not obj:
            return '[]'

        lines = ['[']
        for i in range(len(obj)):
            comma = ',' if i < len(obj) - 1 else ''
            lines.append(
                '  ' * (indent + 1) +
                to_json(obj[i], indent + 1) +
                comma
            )
        lines.append(space + ']')
        return '\n'.join(lines)

    if isinstance(obj, int):
        return str(obj)

    return f'"{obj}"'
def measure_time():
    """Измерение времени выполнения функции"""
    start_time = time.time()
    for i in range(100):
        d = io.StringIO(hernya)
        result = parse_yaml(d)
        to_json(result)
        d.close()
    end_time = time.time()
    total_time = end_time - start_time
    
    return total_time * 100


with open('schedule.yaml', encoding="utf-8") as f:
    res = parse_yaml(f)
    print(res)
    # print(to_json(res))

with open('schedule.yaml', encoding='utf-8') as f:
    hernya = f.read()
    print(measure_time())