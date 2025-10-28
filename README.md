# Flask图表可视化应用

一个基于Flask和Matplotlib的图表可视化Web应用，支持多种专业图表类型。

## 功能特性

- **多种图表类型**: 支持8种专业图表可视化
- **中文字体支持**: 完整的简体中文显示支持
- **用户交互**: 允许用户自定义数据和图表参数
- **响应式界面**: 基于Bootstrap的现代化Web界面

## 支持的图表类型

1. **柱形图** - 电商平台品类月销售额统计
2. **多组水平条形图** - 不同城市季度消费支出对比
3. **箱型图** - 不同工艺下零件质量分布
4. **折线图** - 公司营收利润年度趋势
5. **直方图** - 班级数学成绩频率分布
6. **饼图** - 项目团队专业构成比例
7. **气泡图** - 城市人口GDP收入关系
8. **堆积面积图** - APP用户来源变化情况
9. **误差棒图** - 实验反应强度不确定性
10. **雷达图** - 产品性能指标对比

## 技术栈

- **后端**: Flask (Python Web框架)
- **图表库**: Matplotlib (专业图表生成)
- **前端**: HTML5 + Bootstrap + JavaScript
- **数据处理**: NumPy

## 安装和运行

### 环境要求

- Python 3.7+
- pip包管理器

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

## 项目结构

```
├── app.py                 # Flask应用主文件
├── templates/
│   └── index.html         # 前端界面模板
├── requirements.txt       # Python依赖包列表
├── user_data.json         # 用户自定义数据存储
└── README.md             # 项目说明文档
```

## 使用说明

1. **选择图表类型**: 从下拉菜单中选择要查看的图表场景
2. **调整参数**: 可以调整图幅比例、网格显示、图例等参数
3. **自定义数据**: 点击"编辑数据"按钮可以修改图表数据
4. **保存数据**: 可以将自定义数据保存到本地

## 图表特性

### 专业Matplotlib图表

所有图表都使用专业的Matplotlib代码生成，包括：

- **箱型图**: 显示中位数、四分位数和异常值
- **误差棒图**: 显示测量不确定性和标准差
- **直方图**: 真实成绩分布数据模拟
- **气泡图**: 使用颜色映射显示第三个变量
- **堆积面积图**: 专业的面积堆积显示

### 中文字体支持

应用自动检测系统字体，支持：
- Windows: Microsoft YaHei, SimHei
- macOS: Arial Unicode MS, Heiti TC
- Linux: WenQuanYi Micro Hei

## API接口

### 生成图表

```http
POST /generate_chart
Content-Type: application/json

{
  "scenario_id": "scenario1",
  "custom_data": {...},
  "show_x_grid": true,
  "show_y_grid": true,
  "show_legend": true,
  "aspect_ratio": "12:6"
}
```

### 获取场景数据

```http
GET /get_scenario_data/<scenario_id>
```

### 保存用户数据

```http
POST /save_user_data
Content-Type: application/json

{
  "name": "自定义数据集",
  "data": {...}
}
```

## 开发说明

### 添加新的图表类型

1. 在`SCENARIO_DATASETS`中添加新的场景配置
2. 在`generate_chart_image`函数中添加对应的图表处理逻辑
3. 在前端界面中添加对应的选项

### 数据格式

每个图表场景的数据格式如下：

```python
{
    'chartType': 'bar',           # 图表类型
    'title': '图表标题',           # 图表标题
    'data': {                     # 图表数据
        'labels': ['标签1', '标签2'],
        'datasets': [
            {
                'label': '数据集1',
                'data': [1, 2, 3],
                'backgroundColor': '#3498db'
            }
        ]
    },
    'description': '图表描述',
    'requirement': '图表要求'
}
```

## 许可证

本项目采用MIT许可证。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 联系方式

如有问题或建议，请通过GitHub Issues联系我们。