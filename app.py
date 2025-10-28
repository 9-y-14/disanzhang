from flask import Flask, render_template, request, jsonify, send_file
import json
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import numpy as np
import io
import base64
from datetime import datetime
import os
import uuid
import platform

# 设置中文字体支持
def setup_chinese_font():
    """设置中文字体支持"""
    import matplotlib.font_manager as fm
    
    system = platform.system()
    
    if system == 'Windows':
        # Windows系统优先使用微软雅黑字体
        font_list = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS', 'DejaVu Sans']
        
        # 检查字体是否可用
        available_fonts = [f.name for f in fm.fontManager.ttflist]
        for font in font_list:
            if font in available_fonts:
                plt.rcParams['font.sans-serif'] = [font] + font_list
                print(f"使用字体: {font}")
                break
        else:
            # 如果没有找到中文字体，使用默认字体
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
            print("未找到中文字体，使用默认字体")
            
    elif system == 'Darwin':  # macOS
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti TC', 'STHeiti', 'DejaVu Sans']
    else:  # Linux
        plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
    
    # 解决负号显示问题
    plt.rcParams['axes.unicode_minus'] = False
    
    # 设置字体大小
    plt.rcParams['font.size'] = 12
    
    # 设置标题字体大小
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.titleweight'] = 'bold'
    
    # 设置标签字体大小
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10

# 初始化中文字体设置
setup_chinese_font()

app = Flask(__name__)

# 存储用户自定义数据
USER_DATA_FILE = 'user_data.json'

# 初始场景数据定义（只读）
SCENARIO_DATASETS = {
    'scenario1': {
        'chartType': 'bar',
        'title': '电商平台品类月销售额统计',
        'data': {
            'labels': ["电子产品", "服装鞋帽", "家居百货", "美妆个护", "食品生鲜"],
            'datasets': [{
                'label': "销售额(万元)",
                'data': [550, 420, 280, 390, 610],
                'backgroundColor': ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
            }]
        },
        'description': "统计电商平台5个品类的月销售额",
        'requirement': "绘制柱形图，添加标题和轴标签"
    },
    'scenario2': {
        'chartType': 'horizontalBar',
        'title': '城市季度消费支出对比',
        'data': {
            'labels': ["北京", "上海", "广州", "深圳"],
            'datasets': [
                {
                    'label': "Q1支出(元)",
                    'data': [12000, 11500, 9800, 10500],
                    'backgroundColor': '#3498db'
                },
                {
                    'label': "Q2支出(元)",
                    'data': [13500, 12800, 10900, 11900],
                    'backgroundColor': '#e74c3c'
                }
            ]
        },
        'description': "对比4个城市在两个季度的人均消费支出",
        'requirement': "绘制条形图，实现多组数据对比"
    },
    'scenario3': {
        'chartType': 'boxplot',
        'title': '不同工艺零件质量分布',
        'data': {
            'labels': ["工艺A", "工艺B", "工艺C"],
            'ylabel': '质量（克）',
            'colors': ['lightblue', 'lightcoral', 'lightgreen'],
            'datasets': [
                {
                    'label': "工艺A质量",
                    'data': [95, 98, 100, 102, 105, 97, 99, 101, 103, 96, 98, 100, 102, 104, 97, 99, 101, 103, 95, 97, 99, 101, 103, 105, 96, 98, 100, 102, 104, 97, 99, 101, 103, 95, 97, 99, 101, 103, 105, 96, 98, 100, 102, 104, 97, 99, 101, 103, 95, 105]
                },
                {
                    'label': "工艺B质量",
                    'data': [102, 104, 105, 106, 107, 103, 104, 105, 106, 102, 103, 104, 105, 107, 103, 104, 105, 106, 102, 103, 104, 105, 107, 103, 104, 105, 106, 102, 103, 104, 105, 107, 103, 104, 105, 106, 102, 103, 104, 105, 107, 103, 104, 105, 106, 102, 103, 104, 105, 107]
                },
                {
                    'label': "工艺C质量",
                    'data': [90, 92, 95, 97, 100, 88, 91, 94, 96, 99, 87, 90, 93, 95, 98, 86, 89, 92, 94, 97, 85, 88, 91, 93, 96, 84, 87, 90, 92, 95, 83, 86, 89, 91, 94, 82, 85, 88, 90, 93, 81, 84, 87, 89, 92, 80, 83, 86, 88, 91, 130, 60]
                }
            ]
        },
        'description': "分析三组不同工艺下生产零件的质量分布",
        'requirement': "绘制箱形图，显示中位数、四分位数和异常值"
    },
    'scenario4': {
        'chartType': 'line',
        'title': '公司营收利润年度趋势',
        'data': {
            'labels': ["2019", "2020", "2021", "2022", "2023", "2024", "2025"],
            'datasets': [
                {
                    'label': "营收(亿元)",
                    'data': [2.5, 3.1, 4.0, 5.2, 6.5, 7.8, 8.5],
                    'color': '#3498db'
                },
                {
                    'label': "利润(亿元)",
                    'data': [0.5, 0.7, 0.9, 1.3, 1.8, 2.2, 2.5],
                    'color': '#e74c3c'
                }
            ]
        },
        'description': "展示某公司营收和利润的年度变化趋势",
        'requirement': "绘制折线图，在同一坐标系内显示两条折线"
    },
    'scenario5': {
        'chartType': 'histogram',
        'title': '班级数学成绩频率分布',
        'data': {
            'labels': ["40-50", "50-60", "60-70", "70-80", "80-90", "90-100"],
            'datasets': [{
                'label': "学生人数",
                'data': [2, 5, 12, 18, 10, 3],
                'backgroundColor': '#3498db'
            }]
        },
        'description': "分析班级学生数学成绩的频率分布",
        'requirement': "绘制直方图，将数据分为6个区间"
    },
    'scenario6': {
        'chartType': 'pie',
        'title': '项目团队专业构成比例',
        'data': {
            'labels': ["后端开发", "前端开发", "UI/UX设计", "软件测试"],
            'datasets': [{
                'data': [15, 12, 5, 8],
                'colors': ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
            }]
        },
        'description': "展示某项目团队成员的专业构成比例",
        'requirement': "绘制饼图，并显示每个部分的百分比标签"
    },
    'scenario7': {
        'chartType': 'scatter',
        'title': '城市人口GDP收入关系',
        'data': {
            'datasets': [{
                'label': "城市数据",
                'data': [
                    {'x': 300, 'y': 150, 'size': 13},
                    {'x': 1500, 'y': 700, 'size': 18.4},
                    {'x': 800, 'y': 350, 'size': 15.6},
                    {'x': 500, 'y': 200, 'size': 12},
                    {'x': 1200, 'y': 600, 'size': 17},
                    {'x': 900, 'y': 450, 'size': 14}
                ],
                'color': '#3498db'
            }]
        },
        'description': "探究不同城市人口、GDP与人均收入的关系",
        'requirement': "绘制散点图，用点大小映射第三个变量"
    },
    'scenario8': {
        'chartType': 'stackedArea',
        'title': 'APP用户来源变化情况',
        'data': {
            'labels': ["1月", "2月", "3月", "4月", "5月", "6月"],
            'datasets': [
                {
                    'label': "自然流量(万人)",
                    'data': [10, 12, 15, 18, 20, 22],
                    'backgroundColor': 'rgba(52, 152, 219, 0.8)'
                },
                {
                    'label': "广告投放(万人)",
                    'data': [5, 8, 10, 9, 11, 13],
                    'backgroundColor': 'rgba(231, 76, 60, 0.8)'
                },
                {
                    'label': "内容营销(万人)",
                    'data': [3, 4, 6, 8, 10, 12],
                    'backgroundColor': 'rgba(46, 204, 113, 0.8)'
                }
            ]
        },
        'description': "分析某APP活跃用户不同来源随月份的变化情况",
        'requirement': "绘制堆积柱形图，显示各来源的累积和"
    },
    'scenario9': {
        'chartType': 'errorbar',
        'title': '实验反应强度不确定性',
        'data': {
            'labels': ["1小时", "2小时", "4小时", "8小时", "12小时"],
            'datasets': [
                {
                    'label': "平均强度",
                    'data': [15, 22, 35, 48, 55],
                    'backgroundColor': '#3498db'
                },
                {
                    'label': "误差范围",
                    'data': [1.5, 2.0, 3.5, 4.0, 5.5],
                    'backgroundColor': 'rgba(52, 152, 219, 0.3)'
                }
            ]
        },
        'description': "展现某实验在不同处理时间下平均反应强度及其测量不确定性",
        'requirement': "使用柱形图+误差范围显示测量不确定性"
    },
    'scenario10': {
        'chartType': 'radar',
        'title': '产品性能指标对比',
        'data': {
            'labels': ["性能", "设计", "续航", "价格", "服务"],
            'datasets': [
                {
                    'label': "产品A得分",
                    'data': [9.0, 7.5, 8.0, 6.5, 8.5],
                    'color': '#3498db'
                },
                {
                    'label': "产品B得分",
                    'data': [7.0, 8.5, 7.5, 8.0, 7.0],
                    'color': '#e74c3c'
                }
            ]
        },
        'description': "对比两款产品在5个关键性能指标上的得分表现",
        'requirement': "绘制雷达图，以多边形形式展示多维数据"
    }
}

def load_user_data():
    """加载用户自定义数据"""
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_user_data(user_data):
    """保存用户自定义数据"""
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(user_data, f, ensure_ascii=False, indent=2)

def generate_chart_image(chart_type, data, title, show_x_grid=True, show_y_grid=True, show_legend=True, aspect_ratio=(12, 6)):
    """生成图表并返回base64编码的图像"""
    
    # 重新应用中文字体设置
    setup_chinese_font()
    
    # 设置图形大小
    fig_width = aspect_ratio[0] / 2.54  # 转换为厘米
    fig_height = aspect_ratio[1] / 2.54
    
    plt.figure(figsize=(fig_width, fig_height))
    
    try:
        if chart_type == 'bar':
            # 柱形图
            labels = data['labels']
            datasets = data['datasets']
            
            if len(datasets) == 1:
                # 单组柱形图
                dataset = datasets[0]
                plt.bar(labels, dataset['data'], 
                       color=dataset.get('backgroundColor', '#3498db'),
                       alpha=0.8)
                plt.ylabel(dataset['label'])
            else:
                # 多组柱形图
                x = np.arange(len(labels))
                width = 0.8 / len(datasets)
                
                for i, dataset in enumerate(datasets):
                    offset = (i - len(datasets)/2 + 0.5) * width
                    plt.bar(x + offset, dataset['data'], width,
                           label=dataset['label'],
                           color=dataset.get('backgroundColor', f'C{i}'),
                           alpha=0.8)
                
                plt.xticks(x, labels)
                plt.legend()
            
            plt.xlabel('类别')
            
        elif chart_type == 'line':
            # 折线图
            labels = data['labels']
            datasets = data['datasets']
            
            for dataset in datasets:
                plt.plot(labels, dataset['data'], 
                        marker='o', 
                        label=dataset['label'],
                        color=dataset.get('color', '#3498db'),
                        linewidth=2)
            
            plt.xlabel('时间')
            plt.ylabel('数值')
            plt.legend()
            
        elif chart_type == 'pie':
            # 饼图
            labels = data['labels']
            dataset = data['datasets'][0]
            
            plt.pie(dataset['data'], 
                   labels=labels, 
                   autopct='%1.1f%%',
                   colors=dataset.get('colors', plt.cm.Set3.colors))
            
        elif chart_type == 'scatter':
            # 散点图
            dataset = data['datasets'][0]
            points = dataset['data']
            
            x_values = [point['x'] for point in points]
            y_values = [point['y'] for point in points]
            sizes = [point['size'] * 20 for point in points]  # 缩放大小
            
            plt.scatter(x_values, y_values, s=sizes,
                       c=dataset.get('color', '#3498db'),
                       alpha=0.6)
            
            plt.xlabel('人口(万人)')
            plt.ylabel('GDP(亿元)')
            
        elif chart_type == 'radar':
            # 雷达图
            labels = data['labels']
            datasets = data['datasets']
            
            # 闭合数据
            angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
            angles += angles[:1]  # 闭合
            
            fig, ax = plt.subplots(figsize=(fig_width, fig_height), subplot_kw=dict(projection='polar'))
            
            for dataset in datasets:
                values = dataset['data'] + dataset['data'][:1]  # 闭合
                ax.plot(angles, values, 'o-', linewidth=2, label=dataset['label'])
                ax.fill(angles, values, alpha=0.25)
            
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(labels)
            ax.set_ylim(0, 10)
            ax.legend()
        
        elif chart_type == 'stackedArea':
            # 堆积面积图（基于您提供的专业代码）
            labels = data['labels']
            datasets = data['datasets']
            
            # 准备数据
            months = np.arange(1, len(labels) + 1)
            data_arrays = []
            labels_list = []
            
            for dataset in datasets:
                data_arrays.append(dataset['data'])
                labels_list.append(dataset['label'])
            
            # 使用专业的堆积面积图代码
            plt.stackplot(months, *data_arrays, 
                         labels=labels_list, 
                         alpha=0.8)
            
            plt.xlabel('月份')
            plt.ylabel('活跃用户数（万人）')
            plt.grid(axis='y', linestyle='--', alpha=0.7)
            plt.legend()
        
        elif chart_type == 'errorbar':
            # 误差棒图（基于您提供的专业代码）
            labels = data['labels']
            datasets = data['datasets']
            
            # 提取平均强度和误差数据
            time = np.arange(1, len(labels) + 1)
            mean_intensity = datasets[0]['data']
            std_dev = datasets[1]['data']
            
            # 使用专业的误差棒图代码
            plt.errorbar(time, mean_intensity, yerr=std_dev, 
                        fmt='-o', capsize=5, color='teal', 
                        label=datasets[0]['label'])
            
            plt.xlabel('处理时间（小时）')
            plt.ylabel('平均强度')
            plt.grid(axis='both', linestyle='--', alpha=0.7)
            plt.legend(loc='upper left')
        
        elif chart_type == 'boxplot':
            # 箱型图（基于您提供的专业代码）
            labels = data['labels']
            datasets = data['datasets']
            
            # 准备数据
            data_arrays = []
            for dataset in datasets:
                data_arrays.append(dataset['data'])
            
            # 使用专业的箱型图代码
            plt.boxplot(data_arrays, tick_labels=labels)
            
            plt.ylabel('质量（克）')
            plt.grid(axis='y', linestyle='--', alpha=0.7)
        
        elif chart_type == 'horizontalBar':
            # 多组水平条形图（基于您提供的专业代码）
            labels = data['labels']
            datasets = data['datasets']
            
            # 准备数据
            y = np.arange(len(labels))
            bar_height = 0.35
            
            # 使用专业的水平条形图代码
            for i, dataset in enumerate(datasets):
                if i == 0:
                    bar = plt.barh(y, dataset['data'], 
                                  tick_label=labels, 
                                  height=bar_height,
                                  color='coral')
                else:
                    bar = plt.barh(y + bar_height, dataset['data'], 
                                  height=bar_height,
                                  color='skyblue')
            
            plt.xlabel('人均消费支出（元）')
            plt.grid(axis='x', linestyle='--', alpha=0.7)
            
            # 添加图例
            if len(datasets) >= 2:
                plt.legend([bar], ['Q1 支出', 'Q2 支出'], 
                          loc='lower right', 
                          bbox_to_anchor=[0.96, 0.87])
        
        elif chart_type == 'histogram':
            # 直方图（基于您提供的专业代码）
            dataset = data['datasets'][0]
            
            # 准备数据 - 使用随机数据模拟真实成绩分布
            scores = np.random.normal(75, 15, 50)
            scores = np.clip(scores, 40, 100)
            
            # 使用专业的直方图代码
            plt.hist(scores, bins=8, color='orange', edgecolor='black', alpha=0.7)
            
            plt.xlabel('成绩分数')
            plt.ylabel('学生人数（频率）')
            plt.xticks(np.arange(40, 101, 10))
            plt.grid(axis='y', linestyle='--', alpha=0.7)
        
        # 设置通用属性
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.grid(show_x_grid and show_y_grid)
        
        if show_legend and chart_type != 'pie' and chart_type != 'radar':
            plt.legend()
        
        # 保存图像到内存
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        
        # 转换为base64
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        
        plt.close()
        
        return img_base64
        
    except Exception as e:
        plt.close()
        raise e

@app.route('/')
def index():
    """主页面"""
    user_data = load_user_data()
    return render_template('index.html', scenarios=SCENARIO_DATASETS, user_data=user_data)

@app.route('/generate_chart', methods=['POST'])
def generate_chart():
    """生成图表API"""
    try:
        data = request.get_json()
        
        scenario_id = data.get('scenario_id', 'scenario1')
        custom_data = data.get('custom_data')
        show_x_grid = data.get('show_x_grid', True)
        show_y_grid = data.get('show_y_grid', True)
        show_legend = data.get('show_legend', True)
        aspect_ratio = data.get('aspect_ratio', '12:6')
        
        # 获取场景数据
        scenario = SCENARIO_DATASETS.get(scenario_id, SCENARIO_DATASETS['scenario1'])
        
        # 使用自定义数据或默认数据
        chart_data = custom_data if custom_data else scenario['data']
        
        # 解析图幅比例
        try:
            width, height = map(int, aspect_ratio.split(':'))
            aspect_ratio_tuple = (width, height)
        except:
            aspect_ratio_tuple = (12, 6)
        
        # 生成图表
        img_base64 = generate_chart_image(
            chart_type=scenario['chartType'],
            data=chart_data,
            title=scenario['title'],
            show_x_grid=show_x_grid,
            show_y_grid=show_y_grid,
            show_legend=show_legend,
            aspect_ratio=aspect_ratio_tuple
        )
        
        return jsonify({
            'success': True,
            'image': f"data:image/png;base64,{img_base64}",
            'scenario_info': {
                'title': scenario['title'],
                'description': scenario['description'],
                'requirement': scenario['requirement'],
                'chart_type': scenario['chartType']
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/get_scenario_data/<scenario_id>')
def get_scenario_data(scenario_id):
    """获取场景数据API"""
    scenario = SCENARIO_DATASETS.get(scenario_id)
    if scenario:
        return jsonify({
            'success': True,
            'data': scenario['data'],
            'scenario_info': {
                'title': scenario['title'],
                'description': scenario['description'],
                'requirement': scenario['requirement'],
                'chart_type': scenario['chartType']
            }
        })
    else:
        return jsonify({'success': False, 'error': '场景不存在'}), 404

@app.route('/save_user_data', methods=['POST'])
def save_user_data_api():
    """保存用户自定义数据API"""
    try:
        data = request.get_json()
        
        dataset_name = data.get('name', '').strip()
        dataset_data = data.get('data', {})
        
        if not dataset_name:
            return jsonify({'success': False, 'error': '数据集名称不能为空'}), 400
        
        # 验证数据格式
        if not isinstance(dataset_data, dict):
            return jsonify({'success': False, 'error': '数据格式错误'}), 400
        
        # 加载现有用户数据
        user_data = load_user_data()
        
        # 生成唯一ID
        dataset_id = str(uuid.uuid4())
        
        # 保存用户数据
        user_data[dataset_id] = {
            'id': dataset_id,
            'name': dataset_name,
            'data': dataset_data,
            'created_at': datetime.now().isoformat()
        }
        
        save_user_data(user_data)
        
        return jsonify({
            'success': True,
            'dataset_id': dataset_id,
            'message': '数据集保存成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/get_user_data')
def get_user_data_api():
    """获取用户自定义数据API"""
    user_data = load_user_data()
    return jsonify({
        'success': True,
        'user_data': user_data
    })

@app.route('/delete_user_data/<dataset_id>', methods=['DELETE'])
def delete_user_data_api(dataset_id):
    """删除用户自定义数据API"""
    try:
        user_data = load_user_data()
        
        if dataset_id in user_data:
            del user_data[dataset_id]
            save_user_data(user_data)
            return jsonify({'success': True, 'message': '数据集删除成功'})
        else:
            return jsonify({'success': False, 'error': '数据集不存在'}), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # 创建模板目录
    os.makedirs('templates', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)