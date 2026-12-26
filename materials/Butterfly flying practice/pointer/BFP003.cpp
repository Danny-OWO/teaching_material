#include <iostream>
#include <vector>
#include <string>
using namespace std;

int sip(int* flower, int limit) {
    if (*flower < limit)
    {
        int n = *flower;
        *flower = 0;
        return n;
    }
    else
    {
        *flower -= limit;
        return limit;
    }
    return 0;
}

int main() {
    int n, x, y;
    cin >> n;
    vector<int> flowers(n);
    for (int& f : flowers) cin >> f;
    cin >> x >> y;
    int first = sip(&flowers[x - 1], 3);
    int second = sip(&flowers[y - 1], 2);
    cout << first << ' ' << second << '\n';
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << flowers[i];
    }
    cout << '\n';
}
