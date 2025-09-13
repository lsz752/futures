#!C:\Program Files\Python38\python.exe

from tkinter import *
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import re, math, platform
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
import matplotlib.pyplot as plt

class futureOrder:
	"""头寸类

	记录：
	时间: orderTime
	价格：orderPrice
	手数: orderNum
	方向: orderDirection, 1多，-1空
	第几个交易日：tradeDayCount
	第几批建仓：batchNum
	"""

	def __init__(self, orderTime, orderPrice, orderNum, orderDirection, tradeDayCount, batchNum):
		self.orderTime = orderTime
		self.orderPrice = orderPrice
		self.orderNum = orderNum
		self.orderDirection = orderDirection
		self.tradeDayCount = tradeDayCount
		self.batchNum = batchNum
	
	def getTime(self):
		return self.orderTime

	def getOrderPrice(self):
		return self.orderPrice

	def getNum(self):
		return self.orderNum

	def setNum(self, newNum):
		self.orderNum = newNum
		return 0

	def getDirection(self):
		return self.orderDirection

	def getBatchNum(self):
		return self.batchNum

	def getTradeDayCount(self):
		return self.tradeDayCount

	def printSelf(self):
		if self.orderDirection == 1:
			return ("%-3d %s %-5d %-3s 【%d】") % (self.tradeDayCount, self.orderTime[5:10], self.orderPrice, "-"+str(self.orderNum), self.batchNum)
		else:
			return ("%-3d %s %-5d %-3s 【%d】") % (self.tradeDayCount, self.orderTime[5:10], self.orderPrice, str(self.orderNum)+"-", self.batchNum)

def psdQuit():
	fout.close()
	window.quit()
	window.destroy()

def psdLoadFile():
	messagebox.showinfo( "INFO", "0. 专注于期货，不再考虑其他品种！\n1. 不能懈怠，不要赶时间！\n2. 确定机会才做，全年没机会也正常！\n3. 将破未破不做重仓！\n4. 时间一票否决！\n5. 单品种，一年挣5万就很不错了！\n6.模拟看起来快，对应实操非常迟钝，实操不能过于敏感！\n7. 时间和苗头必须同时具备！")
	fileName = filedialog.askopenfilename(filetypes=[("DAT",".dat")])

	fields = re.split(r'/', fileName)
	matchObj = re.match(r'(\D+)\d{4}\.dat', fields[-1])
	code = matchObj.group(1)
	today['pointValue'] = int(pointValueDict[code])

	fin = open(fileName, "r", encoding="utf-8")
	lines = fin.readlines()
	fin.close()

	psd_Label_tradeDay['text'] = '交易日：---'
	psd_Label_tradeToday['text'] = '日期：---'
	date.clear() # 清理日期
	tradeDay.clear() # 清理交易日
	for i in range(0, 5): # 清理 价格 和 plot价格
		price[i].clear()
		plot_price[i].clear()

	for i in range(0, 4): # 清理 价差 和 plot价差
		gap[i].clear()
		plot_gap[i].clear()

	for i in range(0, 3): # 清理 持仓、checkbox(cb)、checkbox对应的变量(cbVar)、操作输入框、头寸记录框
		frec[i].clear()
		
		for item in cb[i]:
			item.place_forget()
		cb[i].clear()
		cbVar[i].clear()

		psd_Entry_OrderAmount[i].delete(0, END)
		psd_Entry_buy[i].delete(0, END)
		psd_Entry_sell[i].delete(0, END)

	today['day'] = 0

	psd_Entry_value_OrderAmout.clear() # 清理与 psd_Entry_OrderAmount 配合的变量
	psd_Entry_buy_all.delete(0, END)
	psd_Entry_sell_all.delete(0, END)
	psd_Entry_profit.delete(0, END)
	psd_Label_income['text'] = '0'

	for line in lines:
		row = re.split('\t', line.strip())

		date.append(row[0])

		y = list(map(myInt, row[1:]))
		for i in range(0, 5):
			price[i].append(y[i])
			plot_price[i].append(None)

		gapy = list(map(lambda x, y : y-x if x!=None and y!=None else None, y[0:-1], y[1:]))
		for i in range(0, 4):
			gap[i].append(gapy[i])
			plot_gap[i].append(None)

	for i in range(1, 4):
		gap[i] = list(map(lambda x, y : x+y if x!=None and y!=None else y, gap[i-1], gap[i]))

	j = 1
	for i in range(0, len(gap[0])):
		if((gap[0][i]!=None and gap[1][i]!=None) or (gap[1][i]!=None and gap[2][i]!=None) or (gap[2][i]!=None and gap[3][i]!=None)):
			tradeDay.append(j)
			j = j + 1
		else:
			tradeDay.append(None)

	today['year'] = date[0][0:4]

	return 0

def psdLoadRecord():
	for i in range(0, 3):
		frec[i].clear()

	fileName = filedialog.askopenfilename(filetypes=[("FREC",".frec")])

	fin = open(fileName, "r", encoding="utf-8")
	lines = fin.readlines()
	fin.close()

	for line in lines:
		(tmp1, tmp2, tmp3, tmp4, tmp5, tmp6) = re.split(r'\s+', line.strip())
		if not re.match(r"^flat*", tmp6):
			matchObj = re.match(r"^(-?)(\d+)(-?)$", tmp5)
			amount = int(matchObj.group(2))
			if matchObj.group(1) == '-':
				direction = 1
			if matchObj.group(3) == '-':
				direction = -1

			matchObj = re.match(r"【(\d+)】", tmp6)
			batchNum = int(matchObj.group(1))

			for i in range(0, 3):
				if contractName[i] == tmp3:
					frec[i].append(futureOrder(tmp2, myInt(tmp4), amount, direction, int(tmp1), batchNum))
					break

	myPosition()
	myShowPosition()
	globals()['drawFlag'] = 'price_all'
	myDraw(drawFlag)

	return 0

def myDraw(flag):
	plt.cla()

	drawStyle = [
		{'color':'crimson', 'marker':'+', 'linestyle':'-', 'label':'Last-05'},
		{'color':'darkviolet', 'marker':'.', 'linestyle':'--', 'label':'Last-09'},
		{'color':'royalblue', 'marker':'*', 'linestyle':'-.', 'label':'This-01'},
		{'color':'olivedrab', 'marker':'1', 'linestyle':':', 'label':'This-05'},
		{'color':'darkorange', 'marker':'x', 'linestyle':'-', 'label':'This-09'},
	]

	if flag == 'price_all':
		for i in range(0, 5):
			ax.plot(date, price[i], color=drawStyle[i]['color'], marker=drawStyle[i]['marker'], linestyle=drawStyle[i]['linestyle'], label=drawStyle[i]['label'])

		localDay = len(tradeDay) - 1
		while tradeDay[localDay]==None:
			localDay = localDay - 1

		myProfit(localDay)

		month = int(date[localDay][5:7])
		localYear = int(date[localDay][0:4])
		if(month<5 and localYear==int(today['year'])):
			priceProbe['Contract'] = 'last09'
			myPriceProbe(price[1], localDay)
		elif(month<9 and localYear==int(today['year'])):
			priceProbe['Contract'] = 'this01'
			myPriceProbe(price[2], localDay)
		else:
			priceProbe['Contract'] = 'this05'
			myPriceProbe(price[3], localDay)

		psd_Label_tradeDay['text'] = '交易日：' + str(tradeDay[localDay])
		psd_Label_tradeToday['text'] = '日期：' + str(date[localDay])
		if(priceProbe['Wave'] > 0):
			psd_Label_wave['text'] = '合约：%s\n极值：(%d, %d)\n范围&波动：(%d, %d, %.2f)' % (priceProbe['Contract'], priceProbe['Max'], priceProbe['Min'], priceProbe['Range'], priceProbe['Wave'], priceProbe['Range']/priceProbe['Wave'])
		else:
			psd_Label_wave['text'] = '合约：%s\n极值：(%d, %d)\n范围&波动：(%d, %d)' % (priceProbe['Contract'], priceProbe['Max'], priceProbe['Min'], priceProbe['Range'], priceProbe['Wave'])
	elif flag == 'price_plot':
		for i in range(0, 5):
			ax.plot(date, plot_price[i], color=drawStyle[i]['color'], marker=drawStyle[i]['marker'], linestyle=drawStyle[i]['linestyle'], label=drawStyle[i]['label'])
	elif flag == 'gap_all':
		for i in range(0, 4):
			ax.plot(date, gap[i], color=drawStyle[i]['color'], marker=drawStyle[i]['marker'], linestyle=drawStyle[i]['linestyle'], label=drawStyle[i]['label'])
	elif flag == 'gap_plot':
		for i in range(0, 4):
			ax.plot(date, plot_gap[i], color=drawStyle[i]['color'], marker=drawStyle[i]['marker'], linestyle=drawStyle[i]['linestyle'], label=drawStyle[i]['label'])

	monthLabel = [
		{'date': '-02-09', 'name': 'Feb'},
		{'date': '-04-09', 'name': 'Apr'},
		{'date': '-06-09', 'name': 'Jun'},
		{'date': '-08-09', 'name': 'Aug'},
		{'date': '-10-09', 'name': 'Oct'},
		{'date': '-12-09', 'name': 'Dec'},
	]
	if re.match(r'price_*', flag):
		for i in range(0, 6):
			ax.text(today['year']+monthLabel[i]['date'], price[0][0], monthLabel[i]['name'], fontsize=18)

		for i in range(0, 3):
			for item in frec[i]: # frec[0] 和 drawStyle[1] 都对应 last09
				if(item.getDirection() == 1):
					ax.scatter(item.getTime(), item.getOrderPrice(), color=drawStyle[i+1]['color'], marker='^', s=100)
				else:
					ax.scatter(item.getTime(), item.getOrderPrice(), color=drawStyle[i+1]['color'], marker='v', s=100)
	elif re.match(r'gap_*', flag):
		for i in range(0, 6):
			ax.text(today['year']+monthLabel[i]['date'], gap[0][0], monthLabel[i]['name'], fontsize=18)

		for i in range(0, 3):
			for item in frec[i]: # frec[0] 和 drawStyle[0] 都对应 last09 - last05
				naturalDay = date.index(item.getTime())
				if(item.getDirection() == 1):
					ax.scatter(item.getTime(), gap[i][naturalDay], color=drawStyle[i]['color'], marker='^', s=100)
				else:
					ax.scatter(item.getTime(), gap[i][naturalDay], color=drawStyle[i]['color'], marker='v', s=100)

	for i in range(2, 13):
		ax.axvline('%s-%02d-01' % (today['year'], i), ls='--', color='red', linewidth=1)
	ax.axvline(today['year']+'-12-31', ls='--', color='red', linewidth=1)

	ax.xaxis.set_visible(False)
	ax.legend()
	ax.grid(visible=True, axis='y')

	canvas.draw()
	toolbar.update()

	return 0

def psdNext():
	day = today['day']
	while day<len(date) and tradeDay[day]==None:
		for i in range(0, 5):
			plot_price[i][day] = price[i][day]
		for i in range(0, 4):
			plot_gap[i][day] = gap[i][day]
		day = day + 1

	if day<len(date):
		for i in range(0, 5):
			plot_price[i][day] = price[i][day]
		for i in range(0, 4):
			plot_gap[i][day] = gap[i][day]

		month = int(date[day][5:7])
		localYear = int(date[day][0:4])
		if(month<5 and localYear==int(today['year'])):
			priceProbe['Contract'] = 'last09'
			myPriceProbe(price[1], day)
		elif(month<9 and localYear==int(today['year'])):
			priceProbe['Contract'] = 'this01'
			myPriceProbe(price[2], day)
		else:
			priceProbe['Contract'] = 'this05'
			myPriceProbe(price[3], day)

		globals()['drawFlag'] = 'price_plot'
		myDraw(drawFlag)
		myProfit(day)

		psd_Label_tradeDay['text'] = '交易日：' + str(tradeDay[day])
		psd_Label_tradeToday['text'] = '日期：' + str(date[day])
		if(priceProbe['Wave'] > 0):
			psd_Label_wave['text'] = '合约：%s\n极值：(%d, %d)\n范围&波动：(%d, %d, %.2f)' % (priceProbe['Contract'], priceProbe['Max'], priceProbe['Min'], priceProbe['Range'], priceProbe['Wave'], priceProbe['Range']/priceProbe['Wave'])
		else:
			psd_Label_wave['text'] = '合约：%s\n极值：(%d, %d)\n范围&波动：(%d, %d)' % (priceProbe['Contract'], priceProbe['Max'], priceProbe['Min'], priceProbe['Range'], priceProbe['Wave'])
		today['day'] = day + 1
	else:
		messagebox.showinfo( "INFO", "数据到头！\n\n请切换下一年！")

	return 0

def psdKey(event):
	if(platform.system()=='Windows'):
		arrowRight = 39
		keyN = 78
		keyD = 68
		keyK = 75
		keyP = 80
		keyJ = 74
	else:
		arrowRight = 114
		keyN = 57
		keyD = 40
		keyK = 45
		keyP = 33
		keyJ = 44

	if(event.keycode==arrowRight or event.keycode==keyN):
		psdNext()
	elif(event.keycode==keyD):
		psdBuy()
	elif(event.keycode==keyK):
		psdSell()
	elif(event.keycode==keyP):
		psdFlat()
	elif(event.keycode==keyJ):
		psdGap()
	else:
		return 0

def psdSell():
	day = today['day']
	if re.match(r"^\d+$", psd_Entry_batch.get()):
		batchNum = int(psd_Entry_batch.get())

		for i in range(0, 3):
			if re.match(r"^\d+$", psd_Entry_OrderAmount[i].get()) and price[i+1][day-1]!=None:
				frec[i].append(futureOrder(date[day-1], price[i+1][day-1], int(psd_Entry_OrderAmount[i].get()), -1, tradeDay[day-1], batchNum))
				fout.write(("%-3d %s %s %-5d %-4s 【%d】\n") % (tradeDay[day-1], date[day-1], contractName[i], price[i+1][day-1], psd_Entry_OrderAmount[i].get()+"-", batchNum))
				psd_Entry_OrderAmount[i].delete(0, END)

		myPosition()
		myShowPosition()
		return 0
	else:
		return 0

def psdBuy():
	day = today['day']
	if re.match(r"^\d+$", psd_Entry_batch.get()):
		batchNum = int(psd_Entry_batch.get())

		for i in range(0, 3):
			if re.match(r"^\d+$", psd_Entry_OrderAmount[i].get()) and price[i+1][day-1]!=None:
				frec[i].append(futureOrder(date[day-1], price[i+1][day-1], int(psd_Entry_OrderAmount[i].get()), 1, tradeDay[day-1], batchNum))
				fout.write(('%-3d %s %s %-5d %-4s 【%d】\n') % (tradeDay[day-1], date[day-1], contractName[i], price[i+1][day-1], '-'+psd_Entry_OrderAmount[i].get(), batchNum))
				psd_Entry_OrderAmount[i].delete(0, END)

		myPosition()
		myShowPosition()
		return 0
	else:
		return 0

def psdFlat():
	day = today['day']
	preIncome = int(psd_Label_income['text'])
	# 计算平仓利润
	flatProfit = 0

	for i in range(0, 3):
		bias = 0
		for item in cbVar[i]:
			index = item.get()
			if index > -1:
				index = index - bias
				if frec[i][index].getDirection() > 0:
					fout.write(("%-3d %s %s %-5d %-4s flat-%d\n") % (tradeDay[day-1], date[day-1], contractName[i], price[i+1][day-1], '-'+str(frec[i][index].getNum()), frec[i][index].getTradeDayCount()))
				else:
					fout.write(("%-3d %s %s %-5d %-4s flat-%d\n") % (tradeDay[day-1], date[day-1], contractName[i], price[i+1][day-1], str(frec[i][index].getNum())+'-', frec[i][index].getTradeDayCount()))
				tmpFlatProfit = (price[i+1][day-1] - frec[i][index].getOrderPrice())*frec[i][index].getDirection()*frec[i][index].getNum()*today['pointValue']
				flatProfit = flatProfit + tmpFlatProfit
				frec[i].remove(frec[i][index])
				bias = bias + 1

	# 找个地方展示平仓利润
	psd_Label_income['text'] = str(preIncome+flatProfit)

	# 更新总仓位
	myPosition()

	# 更新浮盈
	myProfit(day-1)

	# 更新当前持有仓位
	myShowPosition()

	return 0

def myInt(inStr):
	if re.match(r'\d+', inStr):
		return math.ceil(float(inStr))
	else:
		return None

def sumPosition(Entry_sell, Entry_buy, Pos_list):
	Entry_sell.delete(0, END)
	Entry_buy.delete(0, END)
	thisShort = 0
	thisLong = 0

	for item in Pos_list:
		if item.getDirection() == 1:
			thisLong = thisLong + item.getNum()
		else:
			thisShort = thisShort + item.getNum()

	if thisShort>0:
		Entry_sell.insert(END, str(thisShort)+'-')
	if thisLong>0:
		Entry_buy.insert(END, '-'+str(thisLong))

	return (thisShort, thisLong)

# 当前头寸汇总
def myPosition():
	psd_Entry_sell_all.delete(0, END)
	psd_Entry_buy_all.delete(0, END)
	totalLong = 0
	totalShort = 0

	for i in range(0, 3):
		(thisShort, thisLong) = sumPosition(psd_Entry_sell[i], psd_Entry_buy[i], frec[i])
		totalShort += thisShort
		totalLong += thisLong

	if totalShort>0:
		psd_Entry_sell_all.insert(END, str(totalShort)+'-')
	if totalLong>0:
		psd_Entry_buy_all.insert(END, '-'+str(totalLong))

	return 0

def myProfit(localDay):
	"""计算浮盈函数
	
	输入：
	localday：用哪天的数据计算浮盈
	"""
	psd_Entry_profit.delete(0, END)

	# 有仓位才更新浮盈

	if len(frec[0]) + len(frec[1]) + len(frec[2]) > 0:
		while price[1][localDay]==None and price[2][localDay]==None and price[3][localDay]==None:
			localDay = localDay - 1

		totalProfit = 0
		for i in range(0, 3):
			if(price[i+1][localDay]!=None): # price[1] 和 frec[0] 都对应 last09
				for item in frec[i]:
					totalProfit = totalProfit + (price[i+1][localDay] - item.getOrderPrice())*item.getDirection()*item.getNum()

		totalProfit = totalProfit*today['pointValue']
		psd_Entry_profit.insert(END, totalProfit)

	return 0

# 更新当前头寸明细
def myShowPosition():
	for i in range(0, 3):
		for item in cb[i]:
			item.place_forget()

		cb[i].clear()
		cbVar[i].clear()

		j = 0
		for item in frec[i]:
			cbVar[i].append(IntVar(value=-1))
			cb[i].append(Checkbutton(window, text = item.printSelf(), variable = cbVar[i][j], onvalue = j, offvalue = -1, width = 25))
			cb[i][j].place(x=260+i*200, y=655+j*20, anchor='w')
			j = j + 1

	return 0

# 统计最近的价格情况
def myPriceProbe(y, localday):
	tmpy = list(filter(lambda x:x!=None, y[0:localday+1]))
	waveStart = max(0, len(tmpy)-20)
	localy = tmpy[waveStart:]

	priceProbe['Max'] = max(localy)
	priceProbe['Min'] = min(localy)
	priceProbe['Range'] = priceProbe['Max'] - priceProbe['Min']

	waveSum = 0
	waveCount = 0
	for i in range(1, len(localy)):
		waveSum += abs(localy[i] - localy[i-1])
		waveCount += 1
	if(waveCount > 0):
		priceProbe['Wave'] = math.ceil(waveSum / waveCount)
	else:
		priceProbe['Wave'] = 0

def psdGap():
	drawing = globals()['drawFlag']
	if drawing == 'price_all':
		drawing = 'gap_all'
	elif drawing == 'price_plot':
		drawing = 'gap_plot'
	elif drawing == 'gap_all':
		drawing = 'price_all'
	elif drawing == 'gap_plot':
		drawing = 'price_plot'

	myDraw(drawing)
	globals()['drawFlag'] = drawing

	return 0

def digitTest(content):
	if content.isdigit() or content == '': # 从content==''是必须的，否则总有一个数字删不干净
		return True
	else:
		return False

def digitCorrect(content):
	matchObj = re.match(r'^(\d+)(\D*)$', content)
	if matchObj:
		content = matchObj.group(1)
	return True

def dragLabel(event, who):
	posx = who.winfo_x()+event.x
	posy = who.winfo_y()+event.y
	if abs(posx - 888) > 100:
		who.place(x=posx, y=posy, anchor='w')
	else:
		tmp = list(map(lambda x:abs(posy-x), [item['pos'] for item in cb_Label_Text]))
		i = tmp.index(min(tmp))
		who.place(x=888, y=cb_Label_Text[i]['pos'], anchor='w')
	return True

def psdChangeColor(who, var):
	if var.get() == True:
		who['fg'] = 'yellow'
	else:
		who['fg'] = 'black'
	return True

#-----------------------------------------------------------------------------------------------
#------------------------------------------- 主程序 --------------------------------------------
#-----------------------------------------------------------------------------------------------

# 全局变量
date = []
tradeDay = []
price = [[],[],[],[],[]]
plot_price = [[],[],[],[],[]]
gap = [[],[],[],[]]
plot_gap = [[],[],[],[]]

contractName = ['last09', 'this01', 'this05']
frec = [[],[],[]] # 记录对应合约的头寸

today = {'day': 0, 'year': 'init', 'pointValue': 0}
priceProbe = {'Contract': 'NULL', 'Max': -1, 'Min': -1, 'Range': -1,'Wave': -1}

drawFlag = 'init'


pointValueDict = {}
fin = open('code.conf', 'r', encoding='utf-8')
lines = fin.readlines()
fin.close()
for line in lines:
	fields = line.strip().split('#')
	if fields[0]!='代码':
		pointValueDict[fields[0]] = int(fields[2])

cb = [[],[],[]] # checkbox 列表，展示持有头寸
cbVar = [[],[],[]] # checkbox value 列表，记录checkbox的选择情况


fout = open("Record.frec", "w", encoding="utf-8")

window = Tk()
window.title("价格")
window.geometry("1800x1000")
window.bind("<Key>", psdKey)

fig, ax = plt.subplots(figsize=(18, 6), dpi=100)
plt.subplots_adjust(left=0.03, right=0.97, bottom=0.05, top=0.95)
canvas = FigureCanvasTkAgg(fig, master=window)
canvas.get_tk_widget().place(x=10, y=10, anchor='nw')
toolbar = NavigationToolbar2Tk(canvas, window)
canvas.get_tk_widget().place(x=10, y=10, anchor='nw')



#################################################################################################
########################                右侧操作区                ################################
#################################################################################################

digitTest_cmd = window.register(digitTest) # 注册是必要的
digitCorrect_cmd = window.register(digitCorrect)
# 以下使用注册函数，validatecommand 和 invalidcommand 的参数分别是(函数名，输入框的临时值，自定义参数)
# validate 的参数 key 表示输入时触发，focus 表示获得或失去焦点时触发，focusin，focusout，all
# textvaliable 将输入框的值与一个 StringVar 对象绑定，只需要操作 StringVar 的值即可改变输入框的内容
# 只有当 validatecommand 或 invalidcommand 返回 True 时，textvariable 才会获得 '%P' 被 validatecommand 或 invalidcommand 加工过之后的值
psd_Entry_value_OrderAmout = []
psd_Entry_OrderAmount = []
psd_Entry_sell = []
psd_Entry_buy = []
psd_Label = []
for i in range(0, 3):
	psd_Label.append(Label(window, text=contractName[i], font=('microsoft yahei', 12), height=1))
	psd_Label[i].place(x=1560, y=640+i*40, anchor='w')

	psd_Entry_value_OrderAmout.append(StringVar())
	psd_Entry_OrderAmount.append(Entry(window, textvariable=psd_Entry_value_OrderAmout[i], validate='key', validatecommand=(digitTest_cmd, '%P'), invalidcommand=(digitCorrect_cmd, '%P'), bd=3, width=4))
	psd_Entry_OrderAmount[i].place(x=1630, y=640+i*40, anchor='w')

	psd_Entry_sell.append(Entry(window, bd=3, width=6))
	psd_Entry_sell[i].place(x=1680, y=640+i*40, anchor='w')
	psd_Entry_buy.append(Entry(window, bd=3, width=6))
	psd_Entry_buy[i].place(x=1740, y=640+i*40, anchor='w')


###################################
##########     汇总        ########
###################################
psd_Entry_batch = Entry(window, bd=3, width=3)
psd_Entry_batch.place(x=1560, y=760, anchor='w')
psd_Entry_profit = Entry(window, bd=3, width=9)
psd_Entry_profit.place(x=1600, y=760, anchor='w')
psd_Entry_sell_all = Entry(window, bd=3, width=6)
psd_Entry_sell_all.place(x=1680, y=760, anchor='w')
psd_Entry_buy_all = Entry(window, bd=3, width=6)
psd_Entry_buy_all.place(x=1740, y=760, anchor='w')



###################################
#########      操作按钮     ########
###################################
psd_Button_sell = Button(window, bd=3, text ="空", font=('microsoft yahei', 10), width=3, command=psdSell)
psd_Button_buy = Button(window, bd=3, text ="多", font=('microsoft yahei', 10), width=3, command=psdBuy)
psd_Button_flat = Button(window, bd=3, text ="平仓", font=('microsoft yahei', 10), width=3, command=psdFlat)
psd_Button_next = Button(window, bd=3, text ="Next", font=('microsoft yahei', 10), width=3, command=psdNext)

psd_Button_sell.place(x=1800, y=640, anchor='w')
psd_Button_buy.place(x=1800, y=680, anchor='w')
psd_Button_flat.place(x=1800, y=720, anchor='w')
psd_Button_next.place(x=1800, y=760, anchor='w')



###################################
##########     总趋势       ########
###################################
# bind函数第二个参数要求是一个函数对象
# bind("<B1-Motion>", dragLabel(event, LongCB_1))，不行，第二个参数是一个bool值，True
# bind("<B1-Motion>", lambda x=event, y=LongCB_1:dragLabel(x, y))，不行，报event没定义的错
# 只能按下面的写法，event作为一个系统参数，做初始化
cb_Label = []
cb_Label_Var = []
cb_Label_Text = [
	{
		'text': 'P,HC-反复无常，7月始',
		'color': 'red',
		'pos': 660
	},
	{
		'text': 'HC-base 10',
		'color': 'red',
		'pos': 690
	},
	{
		'text': '徘徊第三周打勾？',
		'color': 'red',
		'pos': 720
	},
	{
		'text': '【7X】防亏锁仓',
		'color': 'green',
		'pos': 750
	},
	{
		'text': '【8X】盈利锁仓',
		'color': 'green',
		'pos': 780
	},
	{
		'text': 'HC2401',
		'color': 'green',
		'pos': 810
	}
]

for i in range(0, len(cb_Label_Text)):
	cb_Label_Var.append(BooleanVar())
	cb_Label.append(Checkbutton(window, text = cb_Label_Text[i]['text'], bg='white', indicatoron=False, selectcolor=cb_Label_Text[i]['color'], variable=cb_Label_Var[i]))
	cb_Label[i]['command'] = lambda x=cb_Label[i], y=cb_Label_Var[i]:psdChangeColor(x, y)
	cb_Label[i].place(x=1000, y=cb_Label_Text[i]['pos'], anchor='w')
	cb_Label[i].bind('<B1-Motion>', lambda event, x=cb_Label[i]:dragLabel(event, x))

Label(window, text='1. 数周数！不能追别追！该平及时平！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=650, anchor='w')
Label(window, text='2. 错了随时跑，包括上班，别影响空4周！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=690, anchor='w')
Label(window, text='3. 动手月份2,3,4,5,6,7,9', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=730, anchor='w')
Label(window, text='4. 纵轴不开，趋势不来！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=770, anchor='w')
Label(window, text='5. 一个大幅的意料之外必须锁一半，再来一个，必退！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=810, anchor='w')
Label(window, text='6. 预期徘徊一周下跌，实际徘徊4周，下跌就不能再做了！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=850, anchor='w')
Label(window, text='7. 重仓不可能在趋势的开头，一般在中间，做完马上要锁仓！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=890, anchor='w')
Label(window, text='8. 缓慢爬坡的突破，不做！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=930, anchor='w')
Label(window, text='9. 操作正确的正常亏损，别放在心上！', font=('microsoft yahei', 12), justify='left', bg='yellow', fg='red').place(x=1160, y=970, anchor='w')


#################################################################################################
########################                左侧操作区                ################################
#################################################################################################

psd_Button_load = Button(window, bd=3, text ='Load', font=('microsoft yahei', 12), width=5, command=psdLoadFile)
psd_Button_load.place(x=20, y=760, anchor='w')
psd_Button_loadRecord = Button(window, bd=3, text ='交易谱', font=('microsoft yahei', 12), width=5, command=psdLoadRecord)
psd_Button_loadRecord.place(x=100, y=760, anchor='w')
psd_Button_quit = Button(window, bd=3, text ='Quit', font=('microsoft yahei', 12), width=5, command=psdQuit)
psd_Button_quit.place(x=20, y=810, anchor='w')
psd_Button_gap = Button(window, bd=3, text ='价差', font=('microsoft yahei', 12), width=5, command=psdGap)
psd_Button_gap.place(x=100, y=810, anchor='w')


psd_Label_tradeToday = Label(window, text='日期：---', font=('microsoft yahei', 12), height=1)
psd_Label_tradeToday.place(x=20, y=630, anchor='w')
psd_Label_tradeDay = Label(window, text='交易日：---', font=('microsoft yahei', 12), height=1)
psd_Label_tradeDay.place(x=20, y=670, anchor='w')

psd_Label_wave = Label(window, text='合约：---\n极值：---\n范围&波动：---', font=('microsoft yahei', 12), height=3, justify='left')
psd_Label_wave.place(x=20, y=880, anchor='w')

psd_Label_income = Label(window, text='0', font=('microsoft yahei', 18), height=1)
psd_Label_income.place(x=20, y=710, anchor='w')




#################################################################################################
########################                中间头寸区                ################################
#################################################################################################

for i in range(0, 3):
	Label(window, text=contractName[i], font=('microsoft yahei', 12), height=1).place(x=320+200*i, y=630, anchor='w')

window.mainloop()