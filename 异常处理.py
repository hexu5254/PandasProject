import time

def buy_one_stock(stock_name = 'sh600000'):
    import random
    random = random.random()
    if random >= 8.5:
        return
    else:
        raise ValueError('程序报错')

max_try_num = 5
try_num = 0
while True:
    try:
        buy_one_stock()
    except:
        try_num += 1
        time.sleep(1)
        if try_num > 5:
            print('超过最大尝试次数，下单失败')
            break
    else:
        print('下单成功了')
        break