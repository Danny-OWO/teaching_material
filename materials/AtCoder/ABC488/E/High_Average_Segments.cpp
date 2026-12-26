#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n, k;
    cin >> n >> k;
    vector<int> l  = {};
    for (int i = 0; i < n; i++)
    {
        int o; cin >> o;
        l.push_back(o);
    }
    sort(l.begin(), l.end());
    
    int y = k % n;
    int z = k / n;

    cout << (l[z] + l[y])/2 << endl;


}


