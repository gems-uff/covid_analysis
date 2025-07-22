"""
Script para criar gráficos padronizados com eixos iguais
Lê os dados do metrics.csv e gera gráficos consistentes
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime
import numpy as np

# Configuração do estilo
plt.style.use('default')
sns.set_palette("husl")

# Criar pasta para gráficos padronizados
OUTPUT_DIR = "./graficos_padronizados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    """Carrega os dados do CSV"""
    print("Carregando dados do metrics.csv...")
    df = pd.read_csv('metrics.csv')
    print(f"Dados carregados: {len(df)} registros")
    return df

def get_global_limits(df):
    """Calcula os limites globais para cada métrica"""
    limits = {}
    
    # Agrupar por métrica e calcular min/max
    for metric in df['metric'].unique():
        metric_data = df[df['metric'] == metric]
        max_val = metric_data['value'].max()
        min_val = metric_data['value'].min()
        
        # Adicionar margem de 10%
        margin = (max_val - min_val) * 0.1
        limits[metric] = {
            'min': max(0, min_val - margin),  # Não deixar valores negativos
            'max': max_val + margin
        }
        
        print(f"{metric}: {limits[metric]['min']:.0f} - {limits[metric]['max']:.0f}")
    
    return limits

def create_monthly_chart(df, repo, period, metric, limits, save_path):
    """Cria um gráfico mensal padronizado"""
    
    # Filtrar dados
    data = df[
        (df['repo_name'] == repo) & 
        (df['period'] == period) & 
        (df['metric'] == metric)
    ].copy()
    
    if data.empty:
        print(f"⚠️  Sem dados para {repo} - {period} - {metric}")
        return
    
    # Converter month para datetime para ordenação correta
    data['date'] = pd.to_datetime(data['month'] + '-01')
    data = data.sort_values('date')
    
    # Criar o gráfico
    plt.figure(figsize=(12, 6))
    
    # Plotar linha
    plt.plot(data['date'], data['value'], 
             marker='o', linewidth=2, markersize=6,
             color='#2E8B57', markerfacecolor='#3CB371')
    
    # Configurar eixos com limites globais
    plt.ylim(limits[metric]['min'], limits[metric]['max'])
    
    # Formatação
    plt.title(f"{repo.replace('/', ' / ')}\n{metric.replace('_', ' ').title()} - {period}",
              fontsize=14, fontweight='bold', pad=20)
    
    plt.xlabel("Mês", fontsize=12)
    plt.ylabel(metric.replace('_', ' ').title(), fontsize=12)
    
    # Rotacionar labels do eixo x
    plt.xticks(rotation=45, ha='right')
    
    # Grid sutil
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # Layout ajustado
    plt.tight_layout()
    
    # Salvar
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ {os.path.basename(save_path)}")

def create_comparison_charts(df, limits):
    """Cria gráficos de comparação entre repositórios"""
    
    metrics = df['metric'].unique()
    periods = df['period'].unique()
    
    for period in periods:
        for metric in metrics:
            print(f"\n📊 Criando comparação: {metric} - {period}")
            
            # Filtrar dados
            data = df[
                (df['period'] == period) & 
                (df['metric'] == metric)
            ].copy()
            
            if data.empty:
                continue
            
            # Converter month para datetime
            data['date'] = pd.to_datetime(data['month'] + '-01')
            
            # Criar gráfico de comparação
            plt.figure(figsize=(15, 8))
            
            # Plotar cada repositório
            repos = data['repo_name'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(repos)))
            
            for i, repo in enumerate(repos):
                repo_data = data[data['repo_name'] == repo].sort_values('date')
                plt.plot(repo_data['date'], repo_data['value'], 
                        marker='o', linewidth=2, markersize=4,
                        label=repo.replace('/', ' / '), color=colors[i])
            
            # Configurar eixos com limites globais
            plt.ylim(limits[metric]['min'], limits[metric]['max'])
            
            # Formatação
            plt.title(f"Comparação: {metric.replace('_', ' ').title()} - {period}",
                      fontsize=16, fontweight='bold', pad=20)
            
            plt.xlabel("Mês", fontsize=12)
            plt.ylabel(metric.replace('_', ' ').title(), fontsize=12)
            
            # Legend
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            
            # Rotacionar labels do eixo x
            plt.xticks(rotation=45, ha='right')
            
            # Grid sutil
            plt.grid(True, alpha=0.3, linestyle='--')
            
            # Layout ajustado
            plt.tight_layout()
            
            # Salvar
            filename = f"comparacao_{metric}_{period}.png"
            save_path = os.path.join(OUTPUT_DIR, filename)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✅ {filename}")

def create_summary_dashboard(df):
    """Cria um dashboard resumo"""
    
    print(f"\n📊 Criando dashboard resumo...")
    
    # Preparar dados para o dashboard
    summary_data = []
    
    for period in df['period'].unique():
        for repo in df['repo_name'].unique():
            repo_period_data = df[(df['period'] == period) & (df['repo_name'] == repo)]
            
            if not repo_period_data.empty:
                # Calcular médias por métrica
                for metric in repo_period_data['metric'].unique():
                    metric_data = repo_period_data[repo_period_data['metric'] == metric]
                    avg_value = metric_data['value'].mean()
                    
                    summary_data.append({
                        'repo': repo,
                        'period': period,
                        'metric': metric,
                        'avg_value': avg_value
                    })
    
    summary_df = pd.DataFrame(summary_data)
    
    # Criar dashboard com subplots
    metrics = summary_df['metric'].unique()
    fig, axes = plt.subplots(2, 2, figsize=(20, 12))
    axes = axes.ravel()
    
    for i, metric in enumerate(metrics):
        if i >= 4:  # Máximo 4 métricas
            break
            
        ax = axes[i]
        
        # Criar pivot table para heatmap
        pivot_data = summary_df[summary_df['metric'] == metric].pivot(
            index='repo', columns='period', values='avg_value'
        )
        
        # Heatmap
        sns.heatmap(pivot_data, annot=True, fmt='.0f', cmap='YlOrRd',
                   ax=ax, cbar_kws={'label': 'Média'})
        
        ax.set_title(f"{metric.replace('_', ' ').title()}", fontweight='bold')
        ax.set_xlabel("")
        ax.set_ylabel("")
        
        # Ajustar labels
        ax.set_yticklabels([label.get_text().replace('/', ' / ') for label in ax.get_yticklabels()], rotation=0)
    
    # Remover subplots vazios
    for i in range(len(metrics), 4):
        fig.delaxes(axes[i])
    
    plt.suptitle("Dashboard Resumo - Médias por Período e Repositório", 
                 fontsize=18, fontweight='bold', y=0.98)
    
    plt.tight_layout()
    
    # Salvar
    save_path = os.path.join(OUTPUT_DIR, "dashboard_resumo.png")
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ dashboard_resumo.png")

def main():
    """Função principal"""
    print("=" * 60)
    print("🎨 CRIAÇÃO DE GRÁFICOS PADRONIZADOS")
    print("=" * 60)
    
    # Carregar dados
    df = load_data()
    
    # Calcular limites globais
    print("\n📏 Calculando limites globais para padronização:")
    limits = get_global_limits(df)
    
    # Criar gráficos individuais padronizados
    print(f"\n📊 Criando gráficos individuais padronizados...")
    
    repos = df['repo_name'].unique()
    periods = df['period'].unique()
    metrics = df['metric'].unique()
    
    total_charts = 0
    
    for repo in repos:
        print(f"\n📁 {repo}:")
        repo_dir = os.path.join(OUTPUT_DIR, repo.replace('/', '_'))
        os.makedirs(repo_dir, exist_ok=True)
        
        for period in periods:
            for metric in metrics:
                filename = f"{period}_{metric}.png"
                save_path = os.path.join(repo_dir, filename)
                
                create_monthly_chart(df, repo, period, metric, limits, save_path)
                total_charts += 1
    
    # Criar gráficos de comparação
    print(f"\n📊 Criando gráficos de comparação...")
    create_comparison_charts(df, limits)
    
    # Criar dashboard resumo
    create_summary_dashboard(df)
    
    print(f"\n✅ CONCLUÍDO!")
    print(f"📊 {total_charts} gráficos individuais criados")
    print(f"📊 Gráficos de comparação criados")
    print(f"📊 Dashboard resumo criado")
    print(f"📁 Todos os gráficos salvos em: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
