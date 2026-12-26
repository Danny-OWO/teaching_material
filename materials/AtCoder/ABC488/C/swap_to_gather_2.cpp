#include <bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    cin >> n;
    int ones = 0;
    vector<char> s;
    for (int i = 0; i < n; i++)
    {
        char x;
        cin >> x;
        if (x == '1')
        {
            ones++;
        }
        s.push_back(x);
    }
    
    int min = INT_MAX;

    int index = 0;
    int range = 0;
    for (int i = 0; i < ones; i++)
    {
        if (s[i] == '1')
        {
            range++;
        }
        index++;
    }
    min = ones-range;
    
    while (index < n)
    {
        
        if (s[index-ones] == '1')
        {
            range--;
        }
        if (s[index] == '1')
        {
            range++;
        }
        
        if (min > ones-range)
        {
            min = ones-range;
        }
        index++;
    }
    if (min == INT_MAX)
    {
        min = 0;
    }
    cout << min << endl;
}