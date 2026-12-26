n = int(input())
lst = [int(i) for i in input().split()]
key = 0
r = range(1,n+1,1)
lr = n
sr = set(r)
ans = []
while (key <= n):
    new_r = []
    for i in range(len(r)):
        new_r.append(lst[r[i]-1])
    new_r_length = len(new_r)
    new_r = set(new_r)
    sr = new_r
    new_r = list(new_r)
    lnr = len(new_r)
    ans.append(lr-lnr)
    lr = lnr
    print(new_r)
    key+=1
    r = new_r
print(ans)


