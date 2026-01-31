import numpy as np
from scipy.optimize import fsolve


def read_fv_data():
    final_value = []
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
            print(f"⚠️ Warning: '{clean_item}' is not valid number, skipped")
    return final_value


def find_interest_rate(rate, pmt, pv, n_start, n_total, fv):
    r = rate[0]

    # 正确构建现金流
    cash_flows = [pv] + [0.0] * n_total  # [pv, 0, 0, ..., 0]
    cash_flows[n_total] += fv  # 最后一期 + 终值（无条件！）
    for t in range(n_start, n_total + 1):
        cash_flows[t] += pmt  # 年金起始期到最后一期 + 年金

    # 计算NPV
    npv = sum(cf / ((1 + r) ** t) for t, cf in enumerate(cash_flows))
    return [npv]


if __name__ == "__main__":
    fv_data = read_fv_data()
    if not fv_data:
        print("Cannot access to future values")
        exit()

    pv = float(input('现值 Present Value: '))
    pmt = float(input('每期年金 Periodic Payment: '))
    n_start = int(input('年金从第几期开始 Periodic Payment since which period: '))

    if n_start < 1:
        print("❌ 年金起始期必须 ≥ 1")
        exit()

    print("\n===== IRR 计算结果=====")
    print(f"{'场景':<6} {'期末':<10} {'现金流序列':<50} {'IRR':<12}")
    print("-" * 95)

    for idx, fv in enumerate(fv_data):
        n_total = idx + 1

        # 构建显示用现金流（与函数内逻辑严格一致）
        cf_display = [pv] + [0.0] * n_total
        cf_display[n_total] += fv
        for t in range(n_start, n_total + 1):
            cf_display[t] += pmt

        initial_guess = [0.05]

        try:
            result = fsolve(
                find_interest_rate,
                initial_guess,
                args=(pmt, pv, n_start, n_total, fv),
                xtol=1e-8,
                maxfev=1000
            )
            rate = result[0]
            rate_percent = rate * 100

            # 验证结果合理性
            if not (-0.99 < rate < 10):
                print(f"【{idx + 1}】  第{n_total}期  {cf_display!s:<50} 求解异常 ({rate_percent:.2f}%)")
                continue

            npv_check = find_interest_rate([rate], pmt, pv, n_start, n_total, fv)[0]
            if abs(npv_check) < 1e-6:
                print(f"【{idx + 1}】  第{n_total}期退出  {cf_display!s:<50} {rate_percent:7.4f}%")
            else:
                print(
                    f"【{idx + 1}】  第{n_total}期退出  {cf_display!s:<50} {rate_percent:7.4f}% ⚠️(NPV={npv_check:.2e})")

        except Exception as e:
            print(f"【{idx + 1}】  第{n_total}期退出  {cf_display!s:<50} 求解失败: {type(e).__name__}")

