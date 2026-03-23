import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 创建模拟库存数据
np.random.seed(42)

# 商品类别和名称
categories = ['电子产品', '服装鞋帽', '食品饮料', '日用品', '五金工具']
product_names = {
    '电子产品': ['手机', '笔记本电脑', '平板', '耳机', '充电器', '智能手表'],
    '服装鞋帽': ['T恤', '牛仔裤', '运动鞋', '外套', '帽子', '袜子'],
    '食品饮料': ['牛奶', '面包', '矿泉水', '饼干', '咖啡', '方便面'],
    '日用品': ['牙膏', '洗发水', '洗衣液', '纸巾', '洗洁精', '垃圾袋'],
    '五金工具': ['螺丝刀', '扳手', '电钻', '钳子', '卷尺', '手电筒']
}

# 生成商品数据
products = []
for category in categories:
    for product in product_names[category]:
        products.append({
            '商品ID': f'PRD{len(products)+1:04d}',
            '商品名称': product,
            '类别': category,
            '当前库存': np.random.randint(0, 200),
            '安全库存': np.random.randint(10, 50),
            '积压阈值': np.random.randint(100, 150),
            '单价': round(np.random.uniform(10, 1000), 2),
            '单位': '件'
        })

# 转换为DataFrame
inventory_df = pd.DataFrame(products)

# 生成近7天销量数据
sales_data = []
for product in products:
    for i in range(7):
        sale_date = datetime.now() - timedelta(days=6-i)
        # 模拟销量数据，有些商品可能销量为0（缺货）
        if inventory_df[inventory_df['商品ID'] == product['商品ID']]['当前库存'].values[0] == 0:
            sales = 0
        else:
            sales = np.random.randint(0, 20)
        sales_data.append({
            '商品ID': product['商品ID'],
            '日期': sale_date.strftime('%Y-%m-%d'),
            '销量': sales
        })

sales_df = pd.DataFrame(sales_data)

# 保存数据到Excel文件
with pd.ExcelWriter('inventory_data.xlsx', engine='openpyxl') as writer:
    inventory_df.to_excel(writer, sheet_name='库存表', index=False)
    sales_df.to_excel(writer, sheet_name='销量表', index=False)

print("模拟库存数据已生成：inventory_data.xlsx")
