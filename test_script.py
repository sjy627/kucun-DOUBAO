# -*- coding: utf-8 -*-
import os

# 检查生成的文件
print('=== Generated Files:')
print('--- inventory_charts 目录内容:')
chart_dir = 'inventory_charts'
if os.path.exists(chart_dir):
    for f in os.listdir(chart_dir):
        print(f'  {f}')
else:
    print('  (directory not found)')

print('\n--- 报告文件:')
for f in os.listdir('.'):
    if f.endswith('.txt'):
        print(f'  {f}')

print('\n--- 读取报告内容预览:')
report_file = 'inventory_warning_report.txt'
if os.path.exists(report_file):
    with open(report_file, 'r', encoding='utf-8') as f:
        print(f.read(1000))
else:
    print('  Report not found')
