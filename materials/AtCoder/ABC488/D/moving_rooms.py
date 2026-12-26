n = int(input())
lst = [int(i)-1 for i in input().split()]

key = 1

while key < n:
    new_lst = []

    for i in range(n):
        new_lst.append(lst[lst[i]])

    lst = new_lst
    key *= 2

cnt = [0] * n

for i in lst:
    cnt[i] += 1

ans = 0

for i in cnt:
    ans += i * (i-1) // 2

print(ans)