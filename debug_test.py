# -*- coding: utf-8 -*-
from inventory_analysis import InventoryAnalyzer, InventoryVisualizer, generate_warning_report

print("Starting analysis...")
analyzer = InventoryAnalyzer()
results = analyzer.run_analysis()

if results:
    print("\nAnalysis Results:")
    print(f"Low stock products: {len(results['low_stock'])}")
    print(f"Overstock products: {len(results['overstock'])}")
    print(f"Stockout info: {results['stockout_info']}")
    
    print("\nGenerating charts...")
    visualizer = InventoryVisualizer(results)
    visualizer.generate_all_charts()
    
    print("\nGenerating report...")
    generate_warning_report(results)
    
    print("\nDone!")
