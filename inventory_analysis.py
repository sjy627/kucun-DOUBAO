# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
from datetime import datetime
import os

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False

class InventoryAnalyzer:
    def __init__(self, data_file='inventory_data.xlsx'):
        self.data_file = data_file
        self.inventory_df = None
        self.sales_df = None
        self.analysis_results = {}
        
    def load_data(self):
        """Read inventory and sales data"""
        try:
            self.inventory_df = pd.read_excel(self.data_file, sheet_name='库存表')
            self.sales_df = pd.read_excel(self.data_file, sheet_name='销量表')
            print("Data loaded successfully!")
            return True
        except Exception as e:
            print(f"Data loading failed: {e}")
            return False
    
    def identify_low_stock(self):
        """Identify low stock products (warning)"""
        low_stock = self.inventory_df[self.inventory_df['当前库存'] <= self.inventory_df['安全库存']].copy()
        low_stock['预警等级'] = pd.cut(
            low_stock['当前库存'],
            bins=[-1, 0, low_stock['安全库存'].max()],
            labels=['严重缺货', '库存不足']
        )
        return low_stock
    
    def identify_overstock(self):
        """Identify overstock products (slow-moving)"""
        overstock = self.inventory_df[self.inventory_df['当前库存'] >= self.inventory_df['积压阈值']].copy()
        overstock['积压等级'] = pd.cut(
            overstock['当前库存'],
            bins=[overstock['积压阈值'].min(), 200, float('inf')],
            labels=['轻度积压', '严重积压']
        )
        return overstock
    
    def analyze_sales_trend(self):
        """Analyze sales trend for last 7 days"""
        sales_trend = self.sales_df.groupby('日期')['销量'].sum().reset_index()
        return sales_trend
    
    def calculate_turnover_rate(self):
        """Calculate turnover rate (last 7 days sales / average inventory)"""
        weekly_sales = self.sales_df.groupby('商品ID')['销量'].sum().reset_index()
        weekly_sales.columns = ['商品ID', '近7天销量']
        
        merged = pd.merge(weekly_sales, self.inventory_df, on='商品ID', how='right')
        merged['近7天销量'] = merged['近7天销量'].fillna(0)
        
        merged['周转率'] = merged.apply(
            lambda x: round(x['近7天销量'] / (x['当前库存'] + x['近7天销量'] + 1), 4) * 100,
            axis=1
        )
        return merged[['商品ID', '商品名称', '类别', '当前库存', '近7天销量', '周转率']]
    
    def calculate_stockout_rate(self):
        """Calculate stockout rate"""
        total_products = len(self.inventory_df)
        out_of_stock = len(self.inventory_df[self.inventory_df['当前库存'] == 0])
        stockout_rate = round(out_of_stock / total_products * 100, 2)
        return {
            '总商品数': total_products,
            '缺货商品数': out_of_stock,
            '缺货率': stockout_rate
        }
    
    def run_analysis(self):
        """Execute complete analysis"""
        if not self.load_data():
            return
        
        print("\n" + "="*60)
        print("Inventory Analysis Results")
        print("="*60)
        
        low_stock = self.identify_low_stock()
        self.analysis_results['low_stock'] = low_stock
        
        overstock = self.identify_overstock()
        self.analysis_results['overstock'] = overstock
        
        sales_trend = self.analyze_sales_trend()
        self.analysis_results['sales_trend'] = sales_trend
        
        turnover = self.calculate_turnover_rate()
        self.analysis_results['turnover'] = turnover
        
        stockout_info = self.calculate_stockout_rate()
        self.analysis_results['stockout_info'] = stockout_info
        
        print(f"\n【Statistics Summary】")
        print(f"Total Products: {stockout_info['总商品数']}")
        print(f"Out of Stock: {stockout_info['缺货商品数']}, Stockout Rate: {stockout_info['缺货率']}%")
        print(f"Low Stock Products: {len(low_stock)}")
        print(f"Overstock Products: {len(overstock)}")
        print(f"Last 7 Days Total Sales: {self.sales_df['销量'].sum()}")
        
        return self.analysis_results

class InventoryVisualizer:
    def __init__(self, analysis_results):
        self.results = analysis_results
        self.output_dir = 'inventory_charts'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def plot_stock_distribution(self):
        """Stock level distribution bar chart"""
        inventory_df = self.results['turnover'][['商品名称', '当前库存']].sort_values('当前库存', ascending=False).head(15)
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(inventory_df['商品名称'], inventory_df['当前库存'], color='#3498db')
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                     f'{int(height)}',
                     ha='center', va='bottom')
        
        plt.title('Product Stock Level Distribution (Top15)', fontsize=14, pad=20)
        plt.xlabel('Product Name', fontsize=12)
        plt.ylabel('Stock Quantity', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/stock_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Stock distribution chart saved: stock_distribution.png")
    
    def plot_sales_trend(self):
        """Sales trend line chart"""
        sales_trend = self.results['sales_trend']
        
        plt.figure(figsize=(10, 6))
        plt.plot(sales_trend['日期'], sales_trend['销量'], marker='o', color='#e74c3c', linewidth=2, markersize=8)
        
        for x, y in zip(sales_trend['日期'], sales_trend['销量']):
            plt.text(x, y + 5, str(y), ha='center', va='bottom')
        
        plt.title('Last 7 Days Sales Trend', fontsize=14, pad=20)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Sales Volume', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/sales_trend.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Sales trend chart saved: sales_trend.png")
    
    def plot_stock_status_pie(self):
        """Stock status pie chart"""
        total = self.results['stockout_info']['总商品数']
        out_of_stock = self.results['stockout_info']['缺货商品数']
        low_stock = len(self.results['low_stock']) - out_of_stock
        overstock = len(self.results['overstock'])
        normal = total - out_of_stock - low_stock - overstock
        
        labels = ['Out of Stock', 'Low Stock', 'Normal', 'Overstock']
        sizes = [out_of_stock, low_stock, normal, overstock]
        colors = ['#e74c3c', '#f39c12', '#2ecc71', '#3498db']
        
        plt.figure(figsize=(8, 8))
        wedges, texts, autotexts = plt.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90
        )
        
        plt.title('Stock Status Distribution', fontsize=14, pad=20)
        plt.axis('equal')
        
        plt.legend(wedges, labels, loc="best", bbox_to_anchor=(1, 0, 0.5, 1))
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}/stock_status_pie.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Stock status pie chart saved: stock_status_pie.png")
    
    def generate_all_charts(self):
        """Generate all charts"""
        print("\n" + "="*60)
        print("Generating Visualization Charts")
        print("="*60)
        self.plot_stock_distribution()
        self.plot_sales_trend()
        self.plot_stock_status_pie()
        print(f"\nAll charts saved to directory: {self.output_dir}")

def generate_warning_report(analysis_results, output_file='inventory_warning_report.txt'):
    """Generate inventory warning report"""
    low_stock = analysis_results['low_stock']
    overstock = analysis_results['overstock']
    stockout_info = analysis_results['stockout_info']
    turnover = analysis_results['turnover']
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("                   INVENTORY WARNING REPORT\n")
        f.write("="*70 + "\n")
        f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("【Statistics Summary】\n")
        f.write("-"*70 + "\n")
        f.write(f"Total Products: {stockout_info['总商品数']}\n")
        f.write(f"Out of Stock: {stockout_info['缺货商品数']}\n")
        f.write(f"Stockout Rate: {stockout_info['缺货率']}%\n")
        f.write(f"Low Stock Products: {len(low_stock)}\n")
        f.write(f"Overstock Products: {len(overstock)}\n")
        f.write(f"Last 7 Days Total Sales: {analysis_results['sales_trend']['销量'].sum()}\n\n")
        
        f.write("【Low Stock Products Details】\n")
        f.write("-"*70 + "\n")
        if len(low_stock) > 0:
            f.write(f"{'Product ID':<12} {'Product Name':<15} {'Category':<12} {'Current Stock':<15} {'Safe Stock':<12} {'Warning Level':<15}\n")
            f.write("-"*70 + "\n")
            for _, row in low_stock.iterrows():
                f.write(f"{row['商品ID']:<12} {row['商品名称']:<15} {row['类别']:<12} {row['当前库存']:<15} {row['安全库存']:<12} {row['预警等级']:<15}\n")
        else:
            f.write("No low stock products\n")
        f.write("\n")
        
        f.write("【Overstock Products Details】\n")
        f.write("-"*70 + "\n")
        if len(overstock) > 0:
            f.write(f"{'Product ID':<12} {'Product Name':<15} {'Category':<12} {'Current Stock':<15} {'Overstock Threshold':<20} {'Overstock Level':<15}\n")
            f.write("-"*70 + "\n")
            for _, row in overstock.iterrows():
                f.write(f"{row['商品ID']:<12} {row['商品名称']:<15} {row['类别']:<12} {row['当前库存']:<15} {row['积压阈值']:<20} {row['积压等级']:<15}\n")
        else:
            f.write("No overstock products\n")
        f.write("\n")
        
        f.write("【Turnover Rate Ranking (Bottom 10)】\n")
        f.write("-"*70 + "\n")
        lowest_turnover = turnover.sort_values('周转率').head(10)
        f.write(f"{'Product ID':<12} {'Product Name':<15} {'Category':<12} {'Current Stock':<15} {'Last 7 Days Sales':<20} {'Turnover Rate(%)':<15}\n")
        f.write("-"*70 + "\n")
        for _, row in lowest_turnover.iterrows():
            f.write(f"{row['商品ID']:<12} {row['商品名称']:<15} {row['类别']:<12} {row['当前库存']:<15} {row['近7天销量']:<20} {row['周转率']:<15.2f}\n")
    
    print(f"\nWarning report generated: {output_file}")

def main():
    analyzer = InventoryAnalyzer()
    results = analyzer.run_analysis()
    
    if results:
        visualizer = InventoryVisualizer(results)
        visualizer.generate_all_charts()
        
        generate_warning_report(results)
        
        print("\n" + "="*60)
        print("Inventory Data Analysis Completed!")
        print("="*60)

if __name__ == "__main__":
    main()
