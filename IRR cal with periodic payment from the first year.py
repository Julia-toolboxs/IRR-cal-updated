import numpy as np
from scipy.optimize import fsolve



def read_fv_data():
    final_value=[]
    a = input("input future values in order, separated by ',' ")
    items = a.split(',')

    for item in items:
        clean_item = item.strip()
        if not clean_item:
            continue
        try:
            num = float(clean_item)
            final_value.append(num)
        except ValueError:
            print(f"⚠️ Warning: '{clean_item}' is not valid number，skipped")
    return final_value
    #"""读取Excel文件中的终值数据"""
    #try:
        # 打开Excel文件
        #wb = openpyxl.load_workbook('sample.xlsx')

        # 选择工作表
        #sheet = wb['Sheet1']

        # 读取F列数据(第6列)
        #fv_data = []


        #return fv_data

    #except FileNotFoundError:
        #print("错误：找不到指定的Excel文件")
        #return [], None, None
    #except KeyError:
        #print("错误：工作表'Sheet1'不存在")
        #return [], None, None
    #except Exception as e:
        #print(f"发生错误：{e}")
        #return [], None, None


def find_interest_rate(rate, pmt, pv, n_periods, fv):
    """计算净现值，用于fsolve求解使NPV=0的利率"""
    r = rate[0]  # 每期利率（待求解）

    cash_flows = [pv]  # 第0期

    # 第n到n_periods-1期
    for t in range(1, n_periods):
        cash_flows.append(pmt)

    # 最后一期（第n_periods期）
    cash_flows.append(pmt + fv)

    # 计算净现值
    npv = sum(cf / ((1 + r) ** t) for t, cf in enumerate(cash_flows))

    return [npv]


# 主程序
if __name__ == "__main__":
    # 读取终值数据

    fv_data=read_fv_data()

    #if not fv_data or wb is None or sheet is None:
        #print("Cannot access data!")
        #exit()

    # 参数设置
    pv = input('现值 Present Value')
    pv=float(pv)
    pmt = input('每期年金 Periodic Input Or Output')
    pmt=float(pmt)# 每期年金
    #n=input("从第几期开始有年金输入/输出 From which years")
    #n=int(n)

    # 遍历不同期数（1到45期）
    for i in range(1, len(fv_data)+1):
        # 确保索引正确（列表从0开始）
        if i - 1 < len(fv_data):
            fv = fv_data[i - 1]  # 修正索引偏移
        else:
            print(f"期数 Perod {i} 没有对应的终值数据，跳过")
            continue

        # 初始猜测利率（5%）
        initial_guess = [0.05]

        # 求解使NPV=0的利率
        try:
            result = fsolve(find_interest_rate, initial_guess,
                            args=(pmt, pv, i, fv))
            rate_percent = result[0] * 100  # 转换为百分比
            print(f"期数 Period {i}: IRR = {rate_percent:.4f}%")

            # 写入G列对应单元格（第7列）
            #row_num = i + 1
            #sheet.cell(row=row_num, column=7, value=rate_percent / 100)
            #sheet.cell(row=row_num, column=7).number_format = '0.00%'

        except Exception as e:
            print(f"期数 Period {i} 求解失败: {e}")

    #wb.save('sample.xlsx')
    #print("计算完成，结果已写入Excel文件")
