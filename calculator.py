print('مرحبا بك')
num1=float(input('ادخل اول رقم:'))
oper=input("ادخل العلامه(+,/,-,*,%):")
num2=float(input('ادخل ثاني رقم:'))
if oper=="+":
    rst=(num1+num2)
    print(num1,"+",num2,"=",rst)
elif oper=="-":
	   rst=(num1-num2)
	   print(num1,"-",num2,"=",rst)
elif oper=="/":
      rst=(num1/num2)	
      print(num1,"/",num2,"=",rst)    
elif oper=="%": 
         rst=(num1%num2)     
         print(num1,"%",num2,"=",rst)
elif oper=="*":
 	     rst=(num1*num2)
 	     print(num1,"*",num2,"=",rst)
