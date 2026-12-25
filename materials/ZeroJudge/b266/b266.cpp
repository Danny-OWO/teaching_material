#include <bits/stdc++.h>
using namespace std;

vector<vector<int>> spin(int n, int m, vector<vector<int>> matrix)
{
    vector<vector<int>> lst;
    
    for (int i = m-1; i >= 0; i--)
    {
        vector<int> temp;
        for (int j = 0; j < n ; j++)
        {
            temp.push_back(matrix[j][i]);
        }
        lst.push_back(temp);
    }
    
    return lst;

    
} 

vector<vector<int>> flip(int n, int m, vector<vector<int>> matrix)
{
    vector<vector<int>> lst;
    for (int i = n-1; i >= 0; i--)
    {
        vector<int> temp;
        for (int j = 0; j < m ; j++)
        {
            temp.push_back(matrix[i][j]);
        }
        lst.push_back(temp);
    }
    return lst;
} 

int main()
{
    int n,m,c;
    cin >> n >> m >> c;
    vector<vector<int>> matrix;
    for (int i = 0 ; i < n; i++)
    {
        vector<int> temp;
        for (int j = 0; j < m; j++)
        {
            int t; cin >> t;
            temp.push_back(t);
        }
        matrix.push_back(temp);
    }


    vector<int> move;
    for (int k = 0; k < c; k++)
    {
        int t; cin >> t;
        move.push_back(t);
    }

    
    for (int k = c-1; k >= 0; k--)
    {
        if (move[k] == 0)
        {
            matrix = spin(n,m,matrix);
            swap(n,m);

        }
        else
        {
            matrix = flip(n,m,matrix);
        }
    }

    cout << n << " " << m << endl;
    for (int i = 0 ; i < n; i++)
    {
        for (int j = 0; j < m-1; j++)
        {
            cout << matrix[i][j] << " ";
        }
        cout << matrix[i][m-1] << endl;
    }

}