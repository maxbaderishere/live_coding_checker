# Live Coding

A local LeetCode-style judge: write a `class Solution`, run one command and see which tests pass. All you need is Python 3.12+.

## Solving a problem

1. Read the statement in `problems/two_sum/README.md`
2. Write your solution in `problems/two_sum/solution.py`
3. Check it:

```
python -m judge run two_sum
```

Without a problem name, `python -m judge run` checks the solution you edited last. To list all problems, run `python -m judge list`.

Anything your solution prints with `print` is shown under the test that produced it.

## Problems

Solved a problem? Change `[ ]` to `[x]`. Each line ends with the name to pass to `run`.

### Arrays and hash tables

- [ ] [Two Sum](problems/two_sum/README.md) · easy · `two_sum`
- [ ] [Contains Duplicate](problems/contains_duplicate/README.md) · easy · `contains_duplicate`
- [ ] [Valid Anagram](problems/valid_anagram/README.md) · easy · `valid_anagram`
- [ ] [Group Anagrams](problems/group_anagrams/README.md) · medium · `group_anagrams`
- [ ] [Top K Frequent Elements](problems/top_k_frequent/README.md) · medium · `top_k_frequent`
- [ ] [Product of Array Except Self](problems/product_except_self/README.md) · medium · `product_except_self`
- [ ] [Longest Consecutive Sequence](problems/longest_consecutive/README.md) · medium · `longest_consecutive`

### Two pointers

- [ ] [Move Zeroes](problems/move_zeroes/README.md) · easy · `move_zeroes`
- [ ] [Valid Palindrome](problems/valid_palindrome/README.md) · easy · `valid_palindrome`
- [ ] [3Sum](problems/three_sum/README.md) · medium · `three_sum`
- [ ] [Container With Most Water](problems/container_with_most_water/README.md) · medium · `container_with_most_water`

### Sliding window

- [ ] [Best Time to Buy and Sell Stock](problems/best_time_to_buy_and_sell_stock/README.md) · easy · `best_time_to_buy_and_sell_stock`
- [ ] [Longest Substring Without Repeating Characters](problems/longest_substring_without_repeating/README.md) · medium · `longest_substring_without_repeating`

### Stack

- [ ] [Valid Parentheses](problems/valid_parentheses/README.md) · easy · `valid_parentheses`
- [ ] [Min Stack](problems/min_stack/README.md) · medium · `min_stack`
- [ ] [Daily Temperatures](problems/daily_temperatures/README.md) · medium · `daily_temperatures`

### Binary search

- [ ] [Binary Search](problems/binary_search/README.md) · easy · `binary_search`
- [ ] [Search in Rotated Sorted Array](problems/search_rotated_array/README.md) · medium · `search_rotated_array`

### Linked lists

- [ ] [Reverse Linked List](problems/reverse_linked_list/README.md) · easy · `reverse_linked_list`
- [ ] [Merge Two Sorted Lists](problems/merge_two_sorted_lists/README.md) · easy · `merge_two_sorted_lists`
- [ ] [Remove Nth Node From End of List](problems/remove_nth_node_from_end/README.md) · medium · `remove_nth_node_from_end`
- [ ] [LRU Cache](problems/lru_cache/README.md) · medium · `lru_cache`

### Trees

- [ ] [Maximum Depth of Binary Tree](problems/max_depth_binary_tree/README.md) · easy · `max_depth_binary_tree`
- [ ] [Invert Binary Tree](problems/invert_binary_tree/README.md) · easy · `invert_binary_tree`
- [ ] [Validate Binary Search Tree](problems/validate_bst/README.md) · medium · `validate_bst`
- [ ] [Binary Tree Level Order Traversal](problems/level_order_traversal/README.md) · medium · `level_order_traversal`

### Graphs

- [ ] [Number of Islands](problems/number_of_islands/README.md) · medium · `number_of_islands`
- [ ] [Course Schedule](problems/course_schedule/README.md) · medium · `course_schedule`

### Backtracking

- [ ] [Subsets](problems/subsets/README.md) · medium · `subsets`
- [ ] [Permutations](problems/permutations/README.md) · medium · `permutations`

### Dynamic programming

- [ ] [Climbing Stairs](problems/climbing_stairs/README.md) · easy · `climbing_stairs`
- [ ] [Maximum Subarray](problems/maximum_subarray/README.md) · medium · `maximum_subarray`
- [ ] [House Robber](problems/house_robber/README.md) · medium · `house_robber`
- [ ] [Coin Change](problems/coin_change/README.md) · medium · `coin_change`
- [ ] [Longest Palindromic Substring](problems/longest_palindromic_substring/README.md) · medium · `longest_palindromic_substring`

### Intervals and heaps

- [ ] [Merge Intervals](problems/merge_intervals/README.md) · medium · `merge_intervals`
- [ ] [Kth Largest Element in an Array](problems/kth_largest_element/README.md) · medium · `kth_largest_element`

## Adding a problem

```
python -m judge new ransom_note canConstruct
```

This creates a folder with a statement, a solution template and `tests.json`:

```json
{
  "entry": "canConstruct",
  "cases": [
    {"args": ["aa", "aab"], "expected": true},
    {"args": ["aa", "ab"], "expected": false}
  ]
}
```

`args` holds the method arguments in order. To include the problem in the checklist, add a line to the "Problems" section.

| Field | Values | Default |
|---|---|---|
| `entry` | method name in `Solution`, or the class name when `"kind": "class"` | required |
| `kind` | `function`: check the return value<br>`in_place`: check the modified first argument<br>`class`: check calls to the methods of a class, see `problems/lru_cache` | `function` |
| `compare` | `exact`: exact match<br>`unordered`: element order does not matter<br>`unordered_nested`: order inside nested lists does not matter either<br>`any_of`: `expected` holds a list of accepted answers | `exact` |
| `time_limit` | seconds per test | `2` |

## Code from LeetCode

You can paste a solution as is: `List`, `Optional`, `deque`, `defaultdict`, `Counter`, `heapq`, `ListNode`, `TreeNode` and other common names are available without imports.

Linked lists and trees are built from arrays based on type annotations, so keep the `ListNode` and `TreeNode` annotations and do not redefine these classes.

## Security

Solutions run in a separate process but not in a sandbox: they can access your files and network. Do not run someone else's code without reading it first.

## Testing the judge itself

```
python -m pytest
```
