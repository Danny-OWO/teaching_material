#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    int left, right, drops;
    char side;
    cin >> left >> right >> side >> drops;
    int* p = nullptr;
    if (side == 'R')
    {
        p = &right;
    }
    else
    {
        p = &left;
    }
    (*p) += drops;  
    cout << left << ' ' << right << '\n';
}
