import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import io
import base64


def generate_chart(chart_type: str, data: list, x_column: str, y_column: str, title: str) -> str:
    """
    Draws a chart from query results and returns it as a Base64 PNG string.

    Parameters:
        chart_type : "bar", "pie", "line", "scatter"
        data       : list of dicts from run_query()
        x_column   : column name for x axis (or labels for pie)
        y_column   : column name for y axis (or values for pie)
        title      : chart title

    Returns:
        Base64 encoded PNG string
    """

    try:
        x_values = [str(row[x_column]) for row in data]
        y_values = [float(row[y_column]) for row in data]
    except KeyError as e:
        raise Exception(f"Column not found in query results: {e}")
    except ValueError as e:
        raise Exception(f"Could not convert values to numbers: {e}")

    if not x_values or not y_values:
        raise Exception("No data to plot")

    # ── figure setup ──
    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor('#f9faf9')
    ax.set_facecolor('#f9faf9')

    # ── draw the correct chart type ──
    if chart_type == "bar":
        bars = ax.bar(x_values, y_values, color='#2d6a4f', edgecolor='white', linewidth=0.5)
        ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=11)
        ax.set_ylabel(y_column.replace('_', ' ').title(), fontsize=11)
        # add value labels on top of bars
        for bar, val in zip(bars, y_values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(y_values) * 0.01,
                f'{val:,.1f}',
                ha='center', va='bottom', fontsize=9, color='#333'
            )

    elif chart_type == "pie":
        colors = [
            '#2d6a4f', '#52b788', '#95d5b2',
            '#b7e4c7', '#d8f3dc', '#40916c',
            '#1b4332', '#74c69d'
        ]
        wedges, texts, autotexts = ax.pie(
            y_values,
            labels=x_values,
            autopct='%1.1f%%',
            colors=colors[:len(x_values)],
            startangle=140,
            pctdistance=0.85
        )
        for text in texts:
            text.set_fontsize(10)
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_color('white')

    elif chart_type == "line":
        ax.plot(x_values, y_values, color='#2d6a4f', linewidth=2.5,
                marker='o', markersize=6, markerfacecolor='white',
                markeredgecolor='#2d6a4f', markeredgewidth=2)
        ax.fill_between(range(len(x_values)), y_values,
                        alpha=0.1, color='#2d6a4f')
        ax.set_xticks(range(len(x_values)))
        ax.set_xticklabels(x_values, rotation=45, ha='right')
        ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=11)
        ax.set_ylabel(y_column.replace('_', ' ').title(), fontsize=11)

    elif chart_type == "scatter":
        ax.scatter(x_values, y_values, color='#2d6a4f',
                   s=80, alpha=0.7, edgecolors='white', linewidth=0.5)
        ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=11)
        ax.set_ylabel(y_column.replace('_', ' ').title(), fontsize=11)

    else:
        raise Exception(f"Unsupported chart type: {chart_type}")

    ax.set_title(title, fontsize=13, fontweight='bold',
                 color='#2d6a4f', pad=15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#ddd')
    ax.spines['bottom'].set_color('#ddd')
    ax.tick_params(colors='#555', labelsize=9)

    if chart_type in ("bar", "scatter") and len(x_values) > 4:
        plt.xticks(rotation=30, ha='right')

    plt.tight_layout()


    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=120, bbox_inches='tight')
    buffer.seek(0)
    base64_image = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close(fig)  

    return base64_image

