#include <iostream>
#include <vector>
#include <string>
using namespace std;

int* firstDim(vector<int>& lights, int k) {
    // TODO: 回傳容器內元素的位址。
    
    for (int i = 0; i < lights.size(); i++)
    {
        if (lights[i] < k)
        {
            return &lights[i];
        }
    }
    return nullptr;
}

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> lights(n);
    for (int& light : lights) cin >> light;
    int* p = firstDim(lights, k);
    // TODO: 輸出第一行，必要時調整亮度。
    if (p == nullptr)
    {
        cout << "SAFE" << endl;
    }
    else
    {
        cout << *p << endl;
        (*p) = k;
    }

    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        cout << lights[i];
    }
    cout << '\n';
}
