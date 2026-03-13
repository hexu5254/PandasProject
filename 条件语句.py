stock_code = 'sh600000'

if stock_code.startswith('sh'):
    print('上海股票')
elif stock_code.startswith("sz"):
    print('深圳股票')
else:
    print('不知道哪里来的股票')
    exit()

for i in range(11):
    print(i)

stock_code_list = ['sh600000', 'sh600001', 'sz000001', 'aapl']

for stock_code in stock_code_list:
    if stock_code == 'sh600000':
        print (stock_code, '此股票为浦发银行，我已经知道它是来自上海的股票')
        continue

    if stock_code.startswith('sh'):
        print('上海股票')
    elif stock_code.startswith("sz"):
        print('深圳股票')
    else:
        print('不知道哪里来的股票')

max_num = 10
num = 0
while num < 10:
    num += 1
    print(num)

num2 = 0
while True:
    num2 += 1
    print(num2)
    if num2 == 10:
        break