class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        seen = {}
        for i, num in enumerate(nums):
            print(seen)
            cur = target - num
            if cur in seen:
                return [i, seen[cur]]
            seen[num] = i         
            
