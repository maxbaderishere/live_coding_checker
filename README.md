# Live Coding

Локальный тестировщик задач в стиле LeetCode: пишешь `class Solution`, запускаешь одну команду и видишь, какие тесты прошли. Нужен только Python 3.12+.

## Как решать

1. Прочитай условие в `problems/two_sum/README.md`
2. Напиши решение в `problems/two_sum/solution.py`
3. Проверь его:

```
python -m judge run two_sum
```

Без имени задачи `python -m judge run` проверит решение, которое ты менял последним. Список задач: `python -m judge list`.

Всё, что решение печатает через `print`, показывается под своим тестом.

## Задачи

Решил задачу — замени `[ ]` на `[x]`. В конце строки указано имя для команды `run`.

### Массивы и хеш-таблицы

- [ ] [Two Sum](problems/two_sum/README.md) · лёгкая · `two_sum`
- [ ] [Contains Duplicate](problems/contains_duplicate/README.md) · лёгкая · `contains_duplicate`
- [ ] [Valid Anagram](problems/valid_anagram/README.md) · лёгкая · `valid_anagram`
- [ ] [Group Anagrams](problems/group_anagrams/README.md) · средняя · `group_anagrams`
- [ ] [Top K Frequent Elements](problems/top_k_frequent/README.md) · средняя · `top_k_frequent`
- [ ] [Product of Array Except Self](problems/product_except_self/README.md) · средняя · `product_except_self`
- [ ] [Longest Consecutive Sequence](problems/longest_consecutive/README.md) · средняя · `longest_consecutive`

### Два указателя

- [ ] [Move Zeroes](problems/move_zeroes/README.md) · лёгкая · `move_zeroes`
- [ ] [Valid Palindrome](problems/valid_palindrome/README.md) · лёгкая · `valid_palindrome`
- [ ] [3Sum](problems/three_sum/README.md) · средняя · `three_sum`
- [ ] [Container With Most Water](problems/container_with_most_water/README.md) · средняя · `container_with_most_water`

### Скользящее окно

- [ ] [Best Time to Buy and Sell Stock](problems/best_time_to_buy_and_sell_stock/README.md) · лёгкая · `best_time_to_buy_and_sell_stock`
- [ ] [Longest Substring Without Repeating Characters](problems/longest_substring_without_repeating/README.md) · средняя · `longest_substring_without_repeating`

### Стек

- [ ] [Valid Parentheses](problems/valid_parentheses/README.md) · лёгкая · `valid_parentheses`
- [ ] [Min Stack](problems/min_stack/README.md) · средняя · `min_stack`
- [ ] [Daily Temperatures](problems/daily_temperatures/README.md) · средняя · `daily_temperatures`

### Бинарный поиск

- [ ] [Binary Search](problems/binary_search/README.md) · лёгкая · `binary_search`
- [ ] [Search in Rotated Sorted Array](problems/search_rotated_array/README.md) · средняя · `search_rotated_array`

### Связные списки

- [ ] [Reverse Linked List](problems/reverse_linked_list/README.md) · лёгкая · `reverse_linked_list`
- [ ] [Merge Two Sorted Lists](problems/merge_two_sorted_lists/README.md) · лёгкая · `merge_two_sorted_lists`
- [ ] [Remove Nth Node From End of List](problems/remove_nth_node_from_end/README.md) · средняя · `remove_nth_node_from_end`
- [ ] [LRU Cache](problems/lru_cache/README.md) · средняя · `lru_cache`

### Деревья

- [ ] [Maximum Depth of Binary Tree](problems/max_depth_binary_tree/README.md) · лёгкая · `max_depth_binary_tree`
- [ ] [Invert Binary Tree](problems/invert_binary_tree/README.md) · лёгкая · `invert_binary_tree`
- [ ] [Validate Binary Search Tree](problems/validate_bst/README.md) · средняя · `validate_bst`
- [ ] [Binary Tree Level Order Traversal](problems/level_order_traversal/README.md) · средняя · `level_order_traversal`

### Графы

- [ ] [Number of Islands](problems/number_of_islands/README.md) · средняя · `number_of_islands`
- [ ] [Course Schedule](problems/course_schedule/README.md) · средняя · `course_schedule`

### Перебор

- [ ] [Subsets](problems/subsets/README.md) · средняя · `subsets`
- [ ] [Permutations](problems/permutations/README.md) · средняя · `permutations`

### Динамическое программирование

- [ ] [Climbing Stairs](problems/climbing_stairs/README.md) · лёгкая · `climbing_stairs`
- [ ] [Maximum Subarray](problems/maximum_subarray/README.md) · средняя · `maximum_subarray`
- [ ] [House Robber](problems/house_robber/README.md) · средняя · `house_robber`
- [ ] [Coin Change](problems/coin_change/README.md) · средняя · `coin_change`
- [ ] [Longest Palindromic Substring](problems/longest_palindromic_substring/README.md) · средняя · `longest_palindromic_substring`

### Интервалы и куча

- [ ] [Merge Intervals](problems/merge_intervals/README.md) · средняя · `merge_intervals`
- [ ] [Kth Largest Element in an Array](problems/kth_largest_element/README.md) · средняя · `kth_largest_element`

## Как добавить задачу

```
python -m judge new ransom_note canConstruct
```

Появится папка с условием, заготовкой решения и `tests.json`:

```json
{
  "entry": "canConstruct",
  "cases": [
    {"args": ["aa", "aab"], "expected": true},
    {"args": ["aa", "ab"], "expected": false}
  ]
}
```

`args` содержит аргументы метода по порядку. Чтобы задача попала в чек-лист, добавь строку в раздел «Задачи».

| Поле | Значения | По умолчанию |
|---|---|---|
| `entry` | имя метода в `Solution` или имя класса при `"kind": "class"` | обязательно |
| `kind` | `function`: проверить возвращаемое значение<br>`in_place`: проверить изменённый первый аргумент<br>`class`: проверить вызовы методов класса, пример в `problems/lru_cache` | `function` |
| `compare` | `exact`: точное совпадение<br>`unordered`: порядок элементов не важен<br>`unordered_nested`: не важен и порядок внутри вложенных списков<br>`any_of`: `expected` содержит список допустимых ответов | `exact` |
| `time_limit` | секунды на один тест | `2` |

## Код с LeetCode

Решение можно вставить как есть: `List`, `Optional`, `deque`, `defaultdict`, `Counter`, `heapq`, `ListNode`, `TreeNode` и другие частые имена доступны без импорта.

Списки и деревья создаются из массивов по аннотациям типов, поэтому не удаляй аннотации `ListNode` и `TreeNode` и не объявляй эти классы заново.

## Безопасность

Решение запускается в отдельном процессе, но не в песочнице: у него есть доступ к твоим файлам и сети. Не запускай чужой код, который не прочитал.

## Тесты самого тестировщика

```
python -m pytest
```
