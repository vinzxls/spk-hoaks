from core.fahp import hitung_konsistensi

A = [
    [1,   1/3, 5, 1/5, 9,   1/9],
    [9,   1,   8,   8,   9,   8  ],
    [9,   1/8, 1,   8,   9,   8  ],
    [9,   1/8, 1/8, 1,   9,   8  ],
    [1/9, 1/9, 1/9, 1/9, 1,   1/9],
    [9,   1/8, 1/8, 1/8, 9,   1  ],
]
for k, v in hitung_konsistensi(A).items():
    print(k, v)