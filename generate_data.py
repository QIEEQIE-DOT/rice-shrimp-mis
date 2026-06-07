"""
智慧稻虾种养MIS系统 - 模拟数据生成器
生成六大模块的完整模拟数据
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# ============================================================
# 1. 生产管理数据 - 塘口环境监测数据
# ============================================================
ponds = ["1号塘", "2号塘", "3号塘", "4号塘", "5号塘", "6号塘"]
pond_areas = [8.5, 12.0, 6.8, 10.2, 15.0, 9.3]  # 亩
pond_species = ["小龙虾", "小龙虾", "稻虾混养", "小龙虾", "稻虾混养", "小龙虾"]
pond_status = ["养殖中", "养殖中", "养殖中", "晒塘期", "养殖中", "养殖中"]

production_data = []
base_date = datetime(2026, 5, 1)
for day_offset in range(38):  # 5月1日到6月7日
    current_date = base_date + timedelta(days=day_offset)
    for pond_idx, pond_name in enumerate(ponds):
        hour = random.choice([6, 9, 12, 15, 18, 21])
        record_time = current_date.replace(hour=hour, minute=random.choice([0, 15, 30, 45]))
        
        # 根据日期和塘口生成合理数据
        # 水温随季节和一天时间变化
        base_temp = 22 + 0.15 * day_offset  # 5月逐渐升温
        hour_effect = -2 if hour < 8 else (2 if hour > 16 else 0)
        water_temp = round(base_temp + hour_effect + random.uniform(-1.5, 1.5), 1)
        
        # 溶解氧 (mg/L)，虾塘安全值 > 5mg/L，低于3mg/L需预警
        do_base = 6.5 - 0.02 * day_offset  # 天气变热溶氧下降
        dissolved_oxygen = round(do_base + random.uniform(-2.0, 2.0), 2)
        
        # pH值 6.5-9.0为正常
        ph = round(7.5 + random.uniform(-1.0, 1.5), 2)
        
        # 氨氮 (mg/L)，安全值 < 0.2
        ammonia = round(random.uniform(0.02, 0.35), 3)
        
        # 亚硝酸盐 (mg/L)，安全值 < 0.1
        nitrite = round(random.uniform(0.005, 0.15), 3)
        
        # 透明度 (cm)
        transparency = random.randint(25, 55)
        
        # 水位 (cm)
        water_level = random.randint(80, 150)
        
        # 虾苗密度 (尾/亩)
        density = random.randint(8000, 15000)
        
        # 投喂量 (kg)
        feeding_amount = round(random.uniform(2.0, 8.0), 1)
        
        # 投喂饲料类型
        feed_type = random.choice(["配合饲料", "豆粕", "菜籽饼", "小杂鱼", "螺蛳肉", "玉米"])
        
        # 异常标记
        is_abnormal = dissolved_oxygen < 3.0 or ammonia > 0.2 or nitrite > 0.1 or ph < 6.5 or ph > 9.0
        
        production_data.append({
            "记录时间": record_time.strftime("%Y-%m-%d %H:%M"),
            "塘口编号": pond_name,
            "塘口面积_亩": pond_areas[pond_idx],
            "养殖品种": pond_species[pond_idx],
            "塘口状态": pond_status[pond_idx],
            "水温_℃": water_temp,
            "溶解氧_mgL": dissolved_oxygen,
            "pH值": ph,
            "氨氮_mgL": ammonia,
            "亚硝酸盐_mgL": nitrite,
            "透明度_cm": transparency,
            "水位_cm": water_level,
            "虾苗密度_尾每亩": density,
            "投喂量_kg": feeding_amount,
            "饲料类型": feed_type,
            "是否异常": "是" if is_abnormal else "否"
        })

df_production = pd.DataFrame(production_data)
df_production.to_csv("data/production_data.csv", index=False, encoding="utf-8-sig")
print(f"生产管理数据: {len(df_production)} 条记录")

# ============================================================
# 2. 气象数据
# ============================================================
weather_conditions = ["晴", "多云", "阴", "小雨", "中雨", "大雨", "雷阵雨"]
wind_directions = ["北风", "东北风", "东风", "东南风", "南风", "西南风", "西风", "西北风"]

weather_data = []
for day_offset in range(38):
    current_date = base_date + timedelta(days=day_offset)
    weather = random.choices(
        weather_conditions, 
        weights=[0.25, 0.20, 0.15, 0.15, 0.10, 0.08, 0.07]
    )[0]
    
    temp_high = round(25 + random.uniform(-3, 8), 1)
    temp_low = round(temp_high - random.uniform(5, 12), 1)
    humidity = random.randint(55, 98)
    wind_speed = random.randint(1, 6) if "雨" not in weather else random.randint(3, 8)
    wind_dir = random.choice(wind_directions)
    rainfall = round(random.uniform(0, 25), 1) if "雨" in weather else 0
    pressure = round(1005 + random.uniform(-8, 8), 1)
    
    weather_data.append({
        "日期": current_date.strftime("%Y-%m-%d"),
        "天气": weather,
        "最高温度_℃": temp_high,
        "最低温度_℃": temp_low,
        "湿度_%": humidity,
        "风速_级": wind_speed,
        "风向": wind_dir,
        "降水量_mm": rainfall,
        "气压_hPa": pressure,
        "紫外线指数": random.randint(1, 11)
    })

df_weather = pd.DataFrame(weather_data)
df_weather.to_csv("data/weather_data.csv", index=False, encoding="utf-8-sig")
print(f"气象数据: {len(df_weather)} 条记录")

# ============================================================
# 3. 预警记录
# ============================================================
alert_types = ["水质异常-溶解氧过低", "水质异常-氨氮超标", "水质异常-pH异常", 
               "气象预警-暴雨", "气象预警-高温", "投喂异常", "水位异常-偏低",
               "病害预警", "增氧提醒", "捕捞窗口提醒"]

alert_levels = ["红色预警", "橙色预警", "黄色预警", "蓝色提醒"]

alert_data = []
alert_id = 1
for _ in range(50):
    alert_date = base_date + timedelta(days=random.randint(0, 37))
    alert_time = alert_date.replace(hour=random.randint(5, 22), minute=random.choice([0, 15, 30, 45]))
    alert_type = random.choice(alert_types)
    
    # 根据预警类型设置等级
    if "过低" in alert_type or "超标" in alert_type or "病害" in alert_type:
        level = "红色预警"
    elif "暴雨" in alert_type or "高温" in alert_type:
        level = random.choice(["橙色预警", "红色预警"])
    else:
        level = random.choice(["黄色预警", "蓝色提醒"])
    
    pond = random.choice(ponds)
    status = random.choice(["已处理", "处理中", "待处理"])
    
    alert_data.append({
        "预警编号": f"ALERT-{alert_id:04d}",
        "预警时间": alert_time.strftime("%Y-%m-%d %H:%M"),
        "预警类型": alert_type,
        "预警等级": level,
        "关联塘口": pond,
        "预警详情": f"监测到{pond}{alert_type}，当前数值超出安全范围，建议立即检查并采取相应措施。",
        "处理状态": status,
        "处理人": random.choice(["张三", "李四", "王五", "赵六", ""]) if status != "待处理" else "",
        "处理时间": (alert_time + timedelta(hours=random.randint(1, 6))).strftime("%Y-%m-%d %H:%M") if status != "待处理" else "",
        "处理措施": random.choice([
            "开启增氧机2小时", "换水30%并投放水质改良剂", "减少投喂量50%",
            "投放EM菌调节水质", "捕捞成熟虾只", "排水后重新注水",
            "", ""
        ]) if status != "待处理" else ""
    })
    alert_id += 1

df_alerts = pd.DataFrame(alert_data)
df_alerts.to_csv("data/alert_data.csv", index=False, encoding="utf-8-sig")
print(f"预警数据: {len(df_alerts)} 条记录")

# ============================================================
# 4. 电商订单数据
# ============================================================
platforms = ["淘宝", "京东", "拼多多", "微信小程序", "抖音直播", "社区团购"]
products = [
    {"name": "生态小龙虾-散装", "category": "小龙虾", "price": 38.0, "unit": "斤"},
    {"name": "生态小龙虾-礼盒装3斤", "category": "小龙虾", "price": 128.0, "unit": "盒"},
    {"name": "生态小龙虾-家庭装5斤", "category": "小龙虾", "price": 188.0, "unit": "盒"},
    {"name": "高钙营养米-日常装2.5kg", "category": "稻米", "price": 38.0, "unit": "袋"},
    {"name": "高钙营养米-礼盒装5kg", "category": "稻米", "price": 78.0, "unit": "盒"},
    {"name": "彩色稻香米-混合装", "category": "稻米", "price": 58.0, "unit": "袋"},
    {"name": "观赏水晶虾", "category": "水产", "price": 15.0, "unit": "只"},
    {"name": "黄金米虾", "category": "水产", "price": 25.0, "unit": "只"},
    {"name": "虾稻共生有机米2.5kg", "category": "稻米", "price": 45.0, "unit": "袋"},
]
customers = [f"CUST{i:04d}" for i in range(1, 101)]

order_data = []
order_id = 1
for day_offset in range(38):
    current_date = base_date + timedelta(days=day_offset)
    weekday = current_date.weekday()
    # 周末订单更多
    order_count = random.randint(5, 15) if weekday >= 5 else random.randint(2, 8)
    
    for _ in range(order_count):
        product = random.choice(products)
        quantity = random.randint(1, 5) if product["unit"] == "斤" else random.randint(1, 3)
        unit_price = product["price"]
        
        # 不同平台价格略有差异
        platform = random.choice(platforms)
        if platform in ["拼多多", "社区团购"]:
            unit_price *= random.uniform(0.85, 0.95)
        elif platform in ["微信小程序", "抖音直播"]:
            unit_price *= random.uniform(0.90, 1.00)
        
        total_amount = round(unit_price * quantity, 2)
        shipping_fee = 0 if total_amount > 99 else round(random.uniform(6, 15), 1)
        
        order_time = current_date.replace(
            hour=random.randint(7, 22),
            minute=random.choice([0, 15, 30, 45])
        )
        
        # 物流状态
        ship_status = random.choice(["待发货", "已发货", "已签收", "已完成", "已取消"])
        delivery_company = random.choice(["顺丰速运", "京东物流", "中通快递", "圆通速递"]) if ship_status in ["已发货", "已签收", "已完成"] else ""
        
        order_data.append({
            "订单编号": f"ORD{order_id:06d}",
            "下单时间": order_time.strftime("%Y-%m-%d %H:%M"),
            "平台": platform,
            "客户编号": random.choice(customers),
            "商品名称": product["name"],
            "商品类别": product["category"],
            "单价_元": round(unit_price, 2),
            "数量": quantity,
            "总金额_元": total_amount,
            "运费_元": shipping_fee,
            "实付金额_元": round(total_amount + shipping_fee, 2),
            "支付方式": random.choice(["微信支付", "支付宝", "银行卡", "花呗"]),
            "物流状态": ship_status,
            "快递公司": delivery_company,
            "收货省份": random.choice([
                "湖北省", "湖南省", "江西省", "广东省", "浙江省", "江苏省",
                "北京市", "上海市", "四川省", "河南省", "安徽省", "福建省"
            ]),
            "是否退货": "是" if random.random() < 0.03 else "否",
            "备注": random.choice(["", "请发顺丰", "加冰袋", "周末配送", "送礼包装"]) if random.random() < 0.3 else ""
        })
        order_id += 1

df_orders = pd.DataFrame(order_data)
df_orders.to_csv("data/order_data.csv", index=False, encoding="utf-8-sig")
print(f"订单数据: {len(df_orders)} 条记录")

# ============================================================
# 5. 库存数据
# ============================================================
inventory_data = []
warehouses = ["主仓库-冷库", "主仓库-常温", "前置仓-A区", "前置仓-B区"]

for product in products:
    current_stock = random.randint(20, 500)
    safety_stock = random.randint(10, 50)
    max_stock = random.randint(300, 800)
    
    inventory_data.append({
        "商品名称": product["name"],
        "商品类别": product["category"],
        "SKU编码": f"SKU-{product['category'][:2]}-{random.randint(100,999)}",
        "当前库存": current_stock,
        "安全库存": safety_stock,
        "最大库存": max_stock,
        "库存状态": "库存充足" if current_stock > safety_stock * 3 else ("库存偏低" if current_stock > safety_stock else "库存告急"),
        "存储仓库": random.choice(warehouses),
        "单位": product["unit"],
        "最近入库时间": (base_date + timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d"),
        "保质期至": (base_date + timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d"),
        "供应商": random.choice(["自产", "合作社联合", "周边农户收购", "品牌代工"])
    })

df_inventory = pd.DataFrame(inventory_data)
df_inventory.to_csv("data/inventory_data.csv", index=False, encoding="utf-8-sig")
print(f"库存数据: {len(df_inventory)} 条记录")

# ============================================================
# 6. 客户管理数据
# ============================================================
customer_types = ["B端-餐饮商户", "B端-超市采购", "B端-水产批发", "B端-社区团长",
                  "C端-家庭用户", "C端-水产爱好者", "C端-健康饮食", "C端-礼品采购"]

customer_data = []
for i, cust_id in enumerate(customers):
    cust_type = random.choice(customer_types)
    is_b = "B端" in cust_type
    
    # 客户偏好
    pref_categories = random.sample(["小龙虾", "稻米", "水产"], k=random.randint(1, 2))
    
    purchase_count = random.randint(1, 30)
    total_spent = round(random.uniform(50, 3000), 2)
    avg_order_value = round(total_spent / purchase_count, 2) if purchase_count > 0 else 0
    
    customer_data.append({
        "客户编号": cust_id,
        "客户类型": cust_type,
        "客户姓名": f"客户{i+1}" if "C端" in cust_type else f"商户{random.choice(['A','B','C','D','E'])}{i:02d}",
        "手机号": f"138{random.randint(10000000,99999999)}",
        "省份": random.choice(["湖北", "湖南", "江西", "广东", "浙江", "江苏", "北京", "上海"]),
        "注册时间": (base_date - timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d"),
        "偏好品类": ",".join(pref_categories),
        "累计购买次数": purchase_count,
        "累计消费金额_元": total_spent,
        "平均客单价_元": avg_order_value,
        "最近购买时间": (base_date + timedelta(days=random.randint(0, 37))).strftime("%Y-%m-%d") if random.random() > 0.2 else "",
        "会员等级": random.choice(["普通会员", "银卡会员", "金卡会员", "钻石会员"]),
        "标签": random.choice(["高价值", "活跃", "沉睡", "新用户", "价格敏感", "品质优先", ""]),
        "备注": random.choice(["", "喜欢大规格虾", "定期采购", "送礼需求", "对包装有要求", "可长期合作"])
    })

df_customers = pd.DataFrame(customer_data)
df_customers.to_csv("data/customer_data.csv", index=False, encoding="utf-8-sig")
print(f"客户数据: {len(df_customers)} 条记录")

# ============================================================
# 7. 技术服务工单
# ============================================================
service_sources = ["微信小程序", "公众号留言", "电话咨询", "现场咨询", "村委转交"]
service_types = ["养殖技术咨询", "水质检测请求", "病害诊断", "增氧设备维修",
                 "投喂方案咨询", "捕捞技巧指导", "系统使用指导", "种苗采购咨询"]
service_statuses = ["待受理", "处理中", "已完成", "已关闭"]

service_data = []
for i in range(60):
    submit_date = base_date + timedelta(days=random.randint(0, 37))
    service_type = random.choice(service_types)
    status = random.choice(service_statuses)
    
    service_data.append({
        "工单编号": f"SVC{i+1:04d}",
        "提交时间": submit_date.strftime("%Y-%m-%d %H:%M"),
        "提交渠道": random.choice(service_sources),
        "服务类型": service_type,
        "农户姓名": f"农户{random.choice(['张','李','王','刘','陈','杨','赵','黄','周','吴'])}{random.randint(1,99)}",
        "联系电话": f"139{random.randint(10000000,99999999)}",
        "所属区域": random.choice(["新沟镇", "周老嘴镇", "黄歇口镇", "分盐镇", "福田寺镇"]),
        "塘口数量_亩": random.randint(3, 30),
        "问题描述": f"咨询关于{service_type}的问题，{random.choice(['近期发现异常', '想了解标准操作', '设备出现故障', '需要技术指导', '首次养殖想学习'])}",
        "处理状态": status,
        "处理人": random.choice(["技术员-张工", "技术员-李工", "技术员-王工", ""]) if status != "待受理" else "",
        "处理结果": random.choice([
            "已指导农户正确投喂方法", "已安排现场水质检测", "已诊断并提供治疗方案",
            "已远程指导设备维修", "已提供种苗采购渠道", "", ""
        ]) if status in ["已完成", "已关闭"] else "",
        "完成时间": (submit_date + timedelta(days=random.randint(1, 5))).strftime("%Y-%m-%d %H:%M") if status in ["已完成", "已关闭"] else "",
        "满意度评分": random.randint(3, 5) if status in ["已完成", "已关闭"] else 0
    })

df_services = pd.DataFrame(service_data)
df_services.to_csv("data/service_data.csv", index=False, encoding="utf-8-sig")
print(f"技术服务数据: {len(df_services)} 条记录")

# ============================================================
# 8. 产品溯源数据
# ============================================================
traceability_data = []
for i in range(80):
    product = random.choice(products)
    pond = random.choice(ponds)
    trace_date = base_date + timedelta(days=random.randint(0, 37))
    
    traceability_data.append({
        "溯源编号": f"TRACE{i+1:04d}",
        "商品名称": product["name"],
        "批次号": f"BATCH-{trace_date.strftime('%Y%m%d')}-{random.randint(1,9):02d}",
        "生产塘口": pond,
        "种苗来源": random.choice(["自繁", "省级良种场-荆州", "合作社统一供苗", "湖北水产研究所"]),
        "投苗日期": (trace_date - timedelta(days=random.randint(30, 90))).strftime("%Y-%m-%d"),
        "养殖周期_天": random.randint(30, 90),
        "饲料品牌": random.choice(["通威", "海大", "正大", "自配料"]),
        "用药记录": random.choice(["无用药", "EM菌调水", "生石灰消毒", "益生菌"]),
        "检测报告编号": f"TEST-{random.randint(1000,9999)}",
        "检测结果": random.choice(["合格", "合格", "合格", "合格", "合格", "优等"]),
        "捕捞日期": trace_date.strftime("%Y-%m-%d"),
        "加工方式": random.choice(["鲜活直发", "清洗分拣", "分级包装", ""]),
        "质检员": random.choice(["质检员-陈", "质检员-刘", "质检员-孙"]),
        "发货日期": (trace_date + timedelta(days=1)).strftime("%Y-%m-%d"),
        "溯源二维码": f"QR-{random.randint(100000,999999)}"
    })

df_trace = pd.DataFrame(traceability_data)
df_trace.to_csv("data/traceability_data.csv", index=False, encoding="utf-8-sig")
print(f"产品溯源数据: {len(df_trace)} 条记录")

# ============================================================
# 9. 销量分析汇总数据（按日/按产品/按平台聚合）
# ============================================================
# 直接从订单数据聚合
df_orders_full = pd.DataFrame(order_data)
df_orders_full["日期"] = pd.to_datetime(df_orders_full["下单时间"]).dt.date

# 按日+产品汇总
daily_sales = df_orders_full.groupby(["日期", "商品名称", "平台"]).agg(
    订单数=("订单编号", "count"),
    销售总量=("数量", "sum"),
    销售总额=("总金额_元", "sum")
).reset_index()

daily_sales.to_csv("data/sales_analysis.csv", index=False, encoding="utf-8-sig")
print(f"销量分析数据: {len(daily_sales)} 条记录")

# ============================================================
# 10. 生成Excel汇总文件（一键导入用）
# ============================================================
print("\n正在生成Excel汇总文件...")
with pd.ExcelWriter("data/mis_data_all.xlsx", engine="openpyxl") as writer:
    df_production.to_excel(writer, sheet_name="生产管理", index=False)
    df_weather.to_excel(writer, sheet_name="气象数据", index=False)
    df_alerts.to_excel(writer, sheet_name="预警记录", index=False)
    df_orders.to_excel(writer, sheet_name="订单数据", index=False)
    df_inventory.to_excel(writer, sheet_name="库存管理", index=False)
    df_customers.to_excel(writer, sheet_name="客户管理", index=False)
    df_services.to_excel(writer, sheet_name="技术服务工单", index=False)
    df_trace.to_excel(writer, sheet_name="产品溯源", index=False)
    daily_sales.to_excel(writer, sheet_name="销量分析", index=False)

print("全部数据已生成到 data/mis_data_all.xlsx")
print("\n===== 数据集生成完成 =====")
print(f"生产数据: {len(df_production)} 条 | 气象数据: {len(df_weather)} 条 | 预警记录: {len(df_alerts)} 条")
print(f"订单数据: {len(df_orders)} 条 | 库存数据: {len(df_inventory)} 条 | 客户数据: {len(df_customers)} 条")
print(f"服务工单: {len(df_services)} 条 | 溯源数据: {len(df_trace)} 条 | 销量分析: {len(daily_sales)} 条")
