#include <iostream>
#include <vector>
#include <string>
using namespace std;

int* fullest(vector<int>& flowers) {
    // TODO: 沒有花蜜時回傳 nullptr，並列時保留最早的一朵。
    int n = -1;
    int amount = 0;
    for (int i = 0; i < flowers.size(); i++)
    {
        if (flowers[i] > 0 && flowers[i] > amount)
        {
            n = i;
            amount = flowers[i];
        }
    }
    if (n != -1)
    {
        return &flowers[n];
    }
    return nullptr;
}

int main() {
    int days;
    cin >> days;
    vector<int> flowers;
    while (days--) {
        int m;
        cin >> m;
        while (m--) {
            int drops;
            cin >> drops;
            flowers.push_back(drops);
        }
        int* p = fullest(flowers);
        // TODO: 有目標時可用 p - flowers.data() + 1 取得編號。
        if (p != nullptr)
        {
            (*p) -= 1;
            cout << (int) (p - flowers.data()+1) << " " << *p << endl;
        }
        else
        {
            cout << "REST" << endl; 
        }
    }
}
