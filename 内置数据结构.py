dict_var = {'sh600000': '浦发银行'}
print (dict_var['sh600000'])
print (dict_var.get('sh600000'))

dict_var['sh600000'] = '上证综合指数'
print (dict_var.get('sh600000'))

stock_code = 'sh600000'
print ('sh' in stock_code)

result = 'a,b,c'.split(',')
print (result)

result1 = ','.join(['a','b', 'c'])
print (result1)

print ('sh600000'[0])
print ('sh600000'[:2])
print ('sh600000'[2:])
print (len('sh600000'))

list_var = ['a', 'b', 'c']
print(list_var[0:3:1])