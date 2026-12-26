#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    int a, b;
    string commands;
    cin >> a >> b >> commands;
    int* p = &a;
    for (char cmd : commands) {
        // TODO: 哪些指令改 p？哪些改 *p？
        if (cmd == 'S')
        {
            if (p == &a)
            {
                p = &b;
            }
            else
            {
                p = &a;
            }
        }
        else if (cmd == '+')
        {
            (*p)++;
        }
        else
        {
            if (p == &a)
            {
                (*p) = b;
            }
            else
            {
                (*p) = a;
            }
        }
    }
    cout << a << ' ' << b << ' ' << (p == &a ? 'A' : 'B') << '\n';
}
