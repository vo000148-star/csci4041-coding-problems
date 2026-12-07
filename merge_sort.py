# implement merge sort from scratch using recursion, breaking unsorted list into its elements (divide) and merge together in sorted order (conquer + combine)
# make a brute force algorithm (i.e. Selection sort O(n^2)) to show D&C is faster

import random # generate random datasets
import time # measure runtime

def merge(left, right):
  '''
  Helper function to merge 2 sorted lists into 1 sorted list
  '''
  merged = []
  left_idx = 0
  right_idx = 0

  # compare elements from both lists and append smaller one
  while left_idx < len(left) and right_idx < len(right):
    
    if left[left_idx] <= right[right_idx]:
      merged.append(left[left_idx])
      left_idx += 1
    
    else:
      merged.append(right[right_idx])
      right_idx += 1
  
  # append remaining elements 
  merged.extend(left[left_idx:])
  merged.extend(right[right_idx:])

def merge_sort(list):
  '''
  Sorts a list in ascending order using Divide and Conquer algorithm
  Runtime: O(n logn) 

  Args:
    list (py array) : list of elements of the same type
  '''
  if len(list) <= 1:
      return list

  # 1. Divide: FInd midpoint and split list into 2 halves
  mid = len(list) // 2
  left_half = list[:mid]
  right_half = list[mid:]

  # 2. Conquer: Sort the two halves
  sorted_left = merge_sort(left_half)
  sorted_right = merge_sort(right_half)
  
  # 3. Combine: Merge the 2 sorted halves into a single list
  return merge(sorted_left, sorted_right)

# make random dataset of 15 numbers
sample = [random.randint(1, 100) for _ in range(15)]
print(f'Original list: {sample}')

# measure runtime
start_time = time.perf_counter()
sorted_data = merge_sort(sample)
end_time = time.perf_counter()

print(f'Sorted list: {sorted_data}')
print(f'Time elapsed: {(end_time - start_time) * 1000:.4f} ms')

# brute force algorithm: Selection sort (O(n^2))
def 
