"""
智慧稻虾种养管理信息系统 (Smart Rice-Shrimp MIS)
技术栈: Python + Flask + Pandas + SQLite
功能模块: 生产管理 | 订单库存 | 客户管理 | 技术服务 | 产品溯源 | 数据分析
"""
import os
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, send_file

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rice-shrimp-mis-2026'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(BASE_DIR, 'mis_database.db')

# ============================================================
# 上下文注入（侧边栏/顶部栏使用）
# ============================================================
@app.context_processor
def inject_context():
    return {'current_time': datetime.now().strftime('%Y-%m-%d %H:%M')}

# ============================================================
# 数据库工具
# ============================================================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_and_import_db():
    """初始化数据库并导入所有CSV数据（使用pandas.to_sql，自动处理列名）"""
    csv_table_map = [
        ('production_data.csv', 'production'),
        ('weather_data.csv', 'weather'),
        ('alert_data.csv', 'alerts'),
        ('order_data.csv', 'orders'),
        ('inventory_data.csv', 'inventory'),
        ('customer_data.csv', 'customers'),
        ('service_data.csv', 'services'),
        ('traceability_data.csv', 'traceability'),
    ]

    total = 0
    engine = 'sqlite:///' + DB_PATH  # 无需实际URI，pandas用sqlite3连接

    for csv_file, table in csv_table_map:
        csv_path = os.path.join(DATA_DIR, csv_file)
        if not os.path.exists(csv_path):
            print(f"  [跳过] {csv_file} 不存在")
            continue

        df = pd.read_csv(csv_path, encoding='utf-8-sig')
        # 用 pandas.to_sql 自动创建表结构并插入数据
        conn = sqlite3.connect(DB_PATH)
        df.to_sql(table, conn, if_exists='replace', index=False)
        conn.close()
        total += len(df)
        print(f"  [OK] {csv_file} -> {table}: {len(df)} 条")

    print(f"[完成] 共导入 {total} 条数据")
    return total

# ============================================================
# 路由 - 页面渲染
# ============================================================
@app.route('/')
def index():
    """首页仪表盘"""
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM production");   prod_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders");      order_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM customers");   cust_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM services");    svc_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM alerts WHERE 处理状态 IN ('待处理','处理中')"); active_alerts = cur.fetchone()[0]

    today = datetime.now().strftime('%Y-%m-%d')
    cur.execute("SELECT COUNT(*), COALESCE(SUM(实付金额_元),0) FROM orders WHERE 下单时间 LIKE ?", (f"{today}%",))
    today_orders, today_amount = cur.fetchone()

    # 销量TOP5
    top_p = pd.read_sql("SELECT 商品名称, SUM(数量) as total_qty FROM orders GROUP BY 商品名称 ORDER BY total_qty DESC LIMIT 5", conn)
    top_products = top_p.to_dict('records')

    # 近7日趋势
    order_trend = []
    for i in range(6, -1, -1):
        d = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        cur.execute("SELECT COUNT(*), COALESCE(SUM(实付金额_元),0) FROM orders WHERE 下单时间 LIKE ?", (f"{d}%",))
        cnt, amt = cur.fetchone()
        order_trend.append({'date': d, 'count': cnt, 'amount': round(float(amt or 0), 2)})

    # 库存告急
    low_stock_df = pd.read_sql("SELECT 商品名称, 当前库存, 安全库存 FROM inventory WHERE CAST(当前库存 AS INTEGER) <= CAST(安全库存 AS INTEGER)", conn)
    low_stock = low_stock_df.to_dict('records') if not low_stock_df.empty else []

    # 待处理工单
    cur.execute("SELECT COUNT(*) FROM services WHERE 处理状态 IN ('待受理','处理中')")
    pending_svc = cur.fetchone()[0]

    # 平台分布
    pf = pd.read_sql("SELECT 平台, COUNT(*) as cnt FROM orders GROUP BY 平台 ORDER BY cnt DESC", conn)
    platform_dist = pf.to_dict('records')

    conn.close()
    return render_template('index.html',
        prod_count=prod_count, order_count=order_count,
        cust_count=cust_count, svc_count=svc_count,
        active_alerts=active_alerts, today_orders=today_orders or 0,
        today_amount=today_amount or 0, top_products=top_products,
        order_trend=order_trend, low_stock=low_stock,
        pending_svc=pending_svc, platform_dist=platform_dist)

@app.route('/production')
def production():
    conn = get_db()
    prod_df = pd.read_sql("SELECT * FROM production ORDER BY 记录时间 DESC LIMIT 200", conn)
    weather_df = pd.read_sql("SELECT * FROM weather ORDER BY 日期 DESC LIMIT 10", conn)
    alerts_df = pd.read_sql("SELECT * FROM alerts ORDER BY 预警时间 DESC LIMIT 50", conn)
    pond_stats = pd.read_sql("""
        SELECT 塘口编号 as pond_name, COUNT(*) as rec_cnt,
               ROUND(AVG(CAST(水温_℃ AS REAL)),1) as avg_temp,
               ROUND(AVG(CAST(溶解氧_mgL AS REAL)),2) as avg_do,
               ROUND(AVG(CAST(pH值 AS REAL)),2) as avg_ph
        FROM production GROUP BY 塘口编号
    """, conn)
    abnormal_df = pd.read_sql("SELECT * FROM production WHERE 是否异常='是' ORDER BY 记录时间 DESC LIMIT 20", conn)
    conn.close()
    return render_template('production.html',
        prod_data=prod_df.to_dict('records'),
        weather_data=weather_df.to_dict('records'),
        alerts=alerts_df.to_dict('records'),
        pond_stats=pond_stats.to_dict('records'),
        abnormal_data=abnormal_df.to_dict('records'))

@app.route('/orders')
def orders():
    conn = get_db()
    orders_df = pd.read_sql("SELECT * FROM orders ORDER BY 下单时间 DESC LIMIT 300", conn)
    inventory_df = pd.read_sql("SELECT * FROM inventory ORDER BY 库存状态, CAST(当前库存 AS INTEGER)", conn)
    platform_summary = pd.read_sql("""
        SELECT 平台, COUNT(*) as 订单数, ROUND(SUM(CAST(实付金额_元 AS REAL)),2) as 总金额
        FROM orders GROUP BY 平台 ORDER BY 订单数 DESC
    """, conn)
    conn.close()
    return render_template('orders.html',
        orders=orders_df.to_dict('records'),
        inventory=inventory_df.to_dict('records'),
        platform_summary=platform_summary.to_dict('records'))

@app.route('/customers')
def customers():
    conn = get_db()
    df = pd.read_sql("SELECT * FROM customers ORDER BY CAST(累计消费金额_元 AS REAL) DESC", conn)
    stats = {
        'total': len(df),
        'b_count': len(df[df['客户类型'].str.contains('B端', na=False)]),
        'c_count': len(df[df['客户类型'].str.contains('C端', na=False)]),
        'total_spent': round(df['累计消费金额_元'].astype(float).sum(), 2),
        'avg_spent': round(df['累计消费金额_元'].astype(float).mean(), 2),
    }
    conn.close()
    return render_template('customers.html', customers=df.to_dict('records'), stats=stats)

@app.route('/services')
def services():
    conn = get_db()
    df = pd.read_sql("SELECT * FROM services ORDER BY 提交时间 DESC", conn)
    stats = {
        'total': len(df),
        'pending': len(df[df['处理状态'].isin(['待受理','处理中'])]),
        'completed': len(df[df['处理状态'].isin(['已完成','已关闭'])]),
    }
    type_dist = pd.read_sql("SELECT 服务类型, COUNT(*) as cnt FROM services GROUP BY 服务类型 ORDER BY cnt DESC", conn)
    conn.close()
    return render_template('services.html',
        services=df.to_dict('records'), stats=stats,
        type_dist=type_dist.to_dict('records'))

@app.route('/traceability')
def traceability():
    conn = get_db()
    df = pd.read_sql("SELECT * FROM traceability ORDER BY 捕捞日期 DESC LIMIT 200", conn)
    conn.close()
    return render_template('traceability.html', traces=df.to_dict('records'))

@app.route('/analysis')
def analysis():
    conn = get_db()
    product_rank = pd.read_sql("""
        SELECT 商品名称, 商品类别, COUNT(*) as 订单数,
               SUM(CAST(数量 AS INTEGER)) as 总销量,
               ROUND(SUM(CAST(总金额_元 AS REAL)),2) as 总销售额
        FROM orders GROUP BY 商品名称 ORDER BY 总销量 DESC
    """, conn)

    daily_summary = pd.read_sql("""
        SELECT substr(下单时间,1,10) as 日期,
               COUNT(*) as 订单数,
               ROUND(SUM(CAST(实付金额_元 AS REAL)),2) as 销售额
        FROM orders GROUP BY 日期 ORDER BY 日期 DESC LIMIT 30
    """, conn)

    weekend_analysis = pd.read_sql("""
        SELECT 商品名称,
               SUM(CASE WHEN CAST(strftime('%w', 下单时间) AS INTEGER) IN (0,6) THEN CAST(数量 AS INTEGER) ELSE 0 END) as 周末销量,
               SUM(CASE WHEN CAST(strftime('%w', 下单时间) AS INTEGER) NOT IN (0,6) THEN CAST(数量 AS INTEGER) ELSE 0 END) as 工作日销量
        FROM orders GROUP BY 商品名称 ORDER BY 周末销量 DESC
    """, conn)

    platform_compare = pd.read_sql("""
        SELECT 平台, COUNT(*) as 订单数,
               SUM(CAST(数量 AS INTEGER)) as 总销量,
               ROUND(AVG(CAST(实付金额_元 AS REAL)),2) as 均单价,
               ROUND(SUM(CAST(实付金额_元 AS REAL)),2) as 总金额
        FROM orders GROUP BY 平台 ORDER BY 总金额 DESC
    """, conn)

    province_analysis = pd.read_sql("""
        SELECT 收货省份, COUNT(*) as 订单数, ROUND(SUM(CAST(实付金额_元 AS REAL)),2) as 总金额
        FROM orders GROUP BY 收货省份 ORDER BY 总金额 DESC LIMIT 10
    """, conn)

    hour_dist = pd.read_sql("""
        SELECT CAST(substr(下单时间,12,2) AS INTEGER) as 小时, COUNT(*) as 订单数
        FROM orders GROUP BY 小时 ORDER BY 小时
    """, conn)

    conn.close()
    return render_template('analysis.html',
        product_rank=product_rank.to_dict('records'),
        daily_summary=daily_summary.to_dict('records'),
        weekend_analysis=weekend_analysis.to_dict('records'),
        platform_compare=platform_compare.to_dict('records'),
        province_analysis=province_analysis.to_dict('records'),
        hour_dist=hour_dist.to_dict('records'))

# ============================================================
# API 接口
# ============================================================
@app.route('/api/import', methods=['POST'])
def api_import():
    try:
        total = init_and_import_db()
        return jsonify({'status': 'success', 'imported': total})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/export/<datatype>')
def api_export(datatype):
    mapping = {
        'production': 'production', 'orders': 'orders', 'customers': 'customers',
        'services': 'services', 'traceability': 'traceability', 'alerts': 'alerts',
        'inventory': 'inventory', 'weather': 'weather',
    }
    if datatype not in mapping:
        return '未知类型', 400
    table = mapping[datatype]
    conn = get_db()
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    conn.close()
    export_path = os.path.join(DATA_DIR, f'export_{datatype}.csv')
    df.to_csv(export_path, index=False, encoding='utf-8-sig')
    return send_file(export_path, as_attachment=True, download_name=f'{datatype}.csv')

# ============================================================
# 启动入口
# ============================================================
if __name__ == '__main__':
    print('=' * 60)
    print('  智慧稻虾种养管理信息系统 (Smart Rice-Shrimp MIS)')
    print('  技术栈: Python + Flask + SQLite + Pandas')
    print('=' * 60)
    init_and_import_db()
    print('\n  系统已启动: http://127.0.0.1:5000')
    print('=' * 60)
    port = int(os.environ.get('PORT', 5000))
    print(f'\n  系统已启动: http://0.0.0.0:{port}')
    print('=' * 60)
    app.run(debug=False, host='0.0.0.0', port=port)
