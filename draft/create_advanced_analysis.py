"""
Script adicional para análises estatísticas avançadas dos dados
Cria gráficos comparativos e análises de tendências
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats
import os

# Configuração
OUTPUT_DIR = "./graficos_padronizados/analises_avancadas"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    """Carrega e prepara os dados"""
    df = pd.read_csv('metrics.csv')
    df['date'] = pd.to_datetime(df['month'] + '-01')
    return df

def create_correlation_analysis(df):
    """Análise de correlação entre métricas"""
    
    print("📊 Criando análise de correlação...")
    
    # Preparar dados para correlação
    correlation_data = []
    
    for repo in df['repo_name'].unique():
        for period in df['period'].unique():
            repo_period = df[(df['repo_name'] == repo) & (df['period'] == period)]
            
            if len(repo_period) > 0:
                # Calcular médias por métrica
                metrics_avg = {}
                for metric in repo_period['metric'].unique():
                    metric_data = repo_period[repo_period['metric'] == metric]
                    metrics_avg[metric] = metric_data['value'].mean()
                
                # Adicionar dados se temos todas as métricas
                if len(metrics_avg) == 4:
                    row = {'repo': repo, 'period': period}
                    row.update(metrics_avg)
                    correlation_data.append(row)
    
    corr_df = pd.DataFrame(correlation_data)
    
    if len(corr_df) > 0:
        # Calcular matriz de correlação
        numeric_cols = ['merges_per_month', 'prs_opened_per_month', 
                       'prs_implemented_per_month', 'new_contributors_per_month']
        corr_matrix = corr_df[numeric_cols].corr()
        
        # Criar heatmap de correlação
        plt.figure(figsize=(10, 8))
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
        
        plt.title('Matriz de Correlação entre Métricas\n(Todos os Repositórios e Períodos)',
                  fontsize=14, fontweight='bold', pad=20)
        
        # Ajustar labels
        labels = [col.replace('_', ' ').title() for col in numeric_cols]
        plt.xticks(range(len(labels)), labels, rotation=45, ha='right')
        plt.yticks(range(len(labels)), labels, rotation=0)
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'correlacao_metricas.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ correlacao_metricas.png")

def create_ranking_analysis(df):
    """Análise de ranking dos repositórios"""
    
    print("📊 Criando análise de ranking...")
    
    # Calcular médias por repositório e período
    ranking_data = []
    
    for period in df['period'].unique():
        period_data = df[df['period'] == period]
        
        for repo in period_data['repo_name'].unique():
            repo_data = period_data[period_data['repo_name'] == repo]
            
            repo_metrics = {}
            for metric in repo_data['metric'].unique():
                metric_values = repo_data[repo_data['metric'] == metric]['value']
                repo_metrics[metric] = metric_values.mean()
            
            if len(repo_metrics) > 0:
                repo_metrics['repo'] = repo
                repo_metrics['period'] = period
                ranking_data.append(repo_metrics)
    
    ranking_df = pd.DataFrame(ranking_data)
    
    if len(ranking_df) > 0:
        # Criar subplots para ranking por métrica
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        axes = axes.ravel()
        
        metrics = ['merges_per_month', 'prs_opened_per_month', 
                  'prs_implemented_per_month', 'new_contributors_per_month']
        
        for i, metric in enumerate(metrics):
            ax = axes[i]
            
            # Dados para o período mais recente (2023-2024)
            recent_data = ranking_df[
                (ranking_df['period'] == '2023-2024') & 
                (ranking_df[metric].notna())
            ].sort_values(metric, ascending=True)
            
            if len(recent_data) > 0:
                # Gráfico de barras horizontal
                bars = ax.barh(range(len(recent_data)), recent_data[metric])
                
                # Colorir barras baseado no valor
                colors = plt.cm.viridis(np.linspace(0, 1, len(recent_data)))
                for bar, color in zip(bars, colors):
                    bar.set_color(color)
                
                # Labels
                ax.set_yticks(range(len(recent_data)))
                ax.set_yticklabels([repo.replace('/', '\n') for repo in recent_data['repo']])
                ax.set_xlabel(metric.replace('_', ' ').title())
                ax.set_title(f'Ranking - {metric.replace("_", " ").title()}\n(Período 2023-2024)',
                           fontweight='bold')
                
                # Adicionar valores nas barras
                for j, (idx, row) in enumerate(recent_data.iterrows()):
                    ax.text(row[metric] + row[metric]*0.01, j, f'{row[metric]:.0f}',
                           va='center', ha='left', fontsize=9)
                
                ax.grid(True, axis='x', alpha=0.3)
        
        plt.suptitle('Ranking dos Repositórios por Métrica (2023-2024)', 
                     fontsize=16, fontweight='bold', y=0.98)
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'ranking_repositorios.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ ranking_repositorios.png")

def create_trend_analysis(df):
    """Análise de tendências temporais"""
    
    print("📊 Criando análise de tendências...")
    
    # Preparar dados mensais
    monthly_data = df.copy()
    monthly_data['year'] = monthly_data['date'].dt.year
    monthly_data['month_num'] = monthly_data['date'].dt.month
    
    # Criar análise de tendência para cada métrica
    metrics = ['merges_per_month', 'prs_opened_per_month', 
              'prs_implemented_per_month', 'new_contributors_per_month']
    
    fig, axes = plt.subplots(2, 2, figsize=(20, 12))
    axes = axes.ravel()
    
    for i, metric in enumerate(metrics):
        ax = axes[i]
        
        metric_data = monthly_data[monthly_data['metric'] == metric]
        
        # Agrupar por mês (independente do ano) para ver sazonalidade
        seasonal_data = metric_data.groupby('month_num')['value'].agg(['mean', 'std']).reset_index()
        
        # Plotar tendência sazonal
        months = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
        
        ax.plot(seasonal_data['month_num'], seasonal_data['mean'], 
               marker='o', linewidth=3, markersize=8, color='#2E8B57')
        
        # Área de desvio padrão
        ax.fill_between(seasonal_data['month_num'], 
                       seasonal_data['mean'] - seasonal_data['std'],
                       seasonal_data['mean'] + seasonal_data['std'],
                       alpha=0.3, color='#2E8B57')
        
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(months)
        ax.set_title(f'Tendência Sazonal - {metric.replace("_", " ").title()}',
                    fontweight='bold', fontsize=12)
        ax.set_ylabel('Valor Médio')
        ax.grid(True, alpha=0.3)
        
        # Adicionar linha de tendência
        x = seasonal_data['month_num']
        y = seasonal_data['mean']
        if len(x) > 1:
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)
            ax.plot(x, p(x), "--", alpha=0.8, color='red', 
                   label=f'Tendência: {"↗" if z[0] > 0 else "↘"}')
            ax.legend()
    
    plt.suptitle('Análise de Sazonalidade (Todos os Repositórios)', 
                 fontsize=16, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'tendencias_sazonais.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    print("✅ tendencias_sazonais.png")

def create_growth_analysis(df):
    """Análise de crescimento entre períodos"""
    
    print("📊 Criando análise de crescimento...")
    
    # Calcular médias por período
    growth_data = []
    
    for repo in df['repo_name'].unique():
        repo_data = df[df['repo_name'] == repo]
        
        for metric in repo_data['metric'].unique():
            metric_data = repo_data[repo_data['metric'] == metric]
            
            # Calcular médias por período
            period_avgs = {}
            for period in metric_data['period'].unique():
                period_data = metric_data[metric_data['period'] == period]
                period_avgs[period] = period_data['value'].mean()
            
            # Calcular crescimento
            if '2018-2019' in period_avgs and '2023-2024' in period_avgs:
                base = period_avgs['2018-2019']
                current = period_avgs['2023-2024']
                
                if base > 0:
                    growth_rate = ((current - base) / base) * 100
                    growth_data.append({
                        'repo': repo,
                        'metric': metric,
                        'base_2018_2019': base,
                        'current_2023_2024': current,
                        'growth_rate': growth_rate
                    })
    
    growth_df = pd.DataFrame(growth_data)
    
    if len(growth_df) > 0:
        # Criar gráfico de crescimento
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        axes = axes.ravel()
        
        metrics = growth_df['metric'].unique()
        
        for i, metric in enumerate(metrics):
            if i >= 4:
                break
                
            ax = axes[i]
            metric_growth = growth_df[growth_df['metric'] == metric].sort_values('growth_rate')
            
            # Cores baseadas no crescimento (verde para positivo, vermelho para negativo)
            colors = ['green' if x >= 0 else 'red' for x in metric_growth['growth_rate']]
            
            bars = ax.barh(range(len(metric_growth)), metric_growth['growth_rate'], color=colors, alpha=0.7)
            
            # Labels
            ax.set_yticks(range(len(metric_growth)))
            ax.set_yticklabels([repo.replace('/', '\n') for repo in metric_growth['repo']])
            ax.set_xlabel('Taxa de Crescimento (%)')
            ax.set_title(f'Crescimento 2018-2019 → 2023-2024\n{metric.replace("_", " ").title()}',
                        fontweight='bold')
            
            # Linha vertical no zero
            ax.axvline(0, color='black', linestyle='-', alpha=0.5)
            
            # Adicionar valores nas barras
            for j, (idx, row) in enumerate(metric_growth.iterrows()):
                value = row['growth_rate']
                ax.text(value + (max(abs(metric_growth['growth_rate'])) * 0.02), j,
                       f'{value:+.0f}%', va='center', ha='left' if value >= 0 else 'right',
                       fontsize=9, fontweight='bold')
            
            ax.grid(True, axis='x', alpha=0.3)
        
        # Remover subplots vazios
        for i in range(len(metrics), 4):
            fig.delaxes(axes[i])
        
        plt.suptitle('Análise de Crescimento (2018-2019 vs 2023-2024)', 
                     fontsize=16, fontweight='bold', y=0.98)
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'analise_crescimento.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ analise_crescimento.png")

def create_statistical_summary(df):
    """Cria resumo estatístico"""
    
    print("📊 Criando resumo estatístico...")
    
    # Calcular estatísticas por métrica e período
    stats_data = []
    
    for period in df['period'].unique():
        for metric in df['metric'].unique():
            data = df[(df['period'] == period) & (df['metric'] == metric)]['value']
            
            if len(data) > 0:
                stats_data.append({
                    'period': period,
                    'metric': metric,
                    'mean': data.mean(),
                    'median': data.median(),
                    'std': data.std(),
                    'min': data.min(),
                    'max': data.max(),
                    'count': len(data)
                })
    
    stats_df = pd.DataFrame(stats_data)
    
    # Salvar como CSV
    stats_df.to_csv(os.path.join(OUTPUT_DIR, 'estatisticas_resumo.csv'), index=False)
    
    print("✅ estatisticas_resumo.csv")

def main():
    """Função principal"""
    print("=" * 60)
    print("🔬 ANÁLISES ESTATÍSTICAS AVANÇADAS")
    print("=" * 60)
    
    # Carregar dados
    df = load_data()
    
    # Executar análises
    create_correlation_analysis(df)
    create_ranking_analysis(df)
    create_trend_analysis(df)
    create_growth_analysis(df)
    create_statistical_summary(df)
    
    print(f"\n✅ ANÁLISES CONCLUÍDAS!")
    print(f"📁 Resultados salvos em: {OUTPUT_DIR}")
    print("\n📊 Arquivos gerados:")
    print("   • correlacao_metricas.png - Matriz de correlação")
    print("   • ranking_repositorios.png - Ranking por métrica") 
    print("   • tendencias_sazonais.png - Análise de sazonalidade")
    print("   • analise_crescimento.png - Crescimento entre períodos")
    print("   • estatisticas_resumo.csv - Dados estatísticos detalhados")

if __name__ == "__main__":
    main()
