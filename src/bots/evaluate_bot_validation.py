"""
Compara a rotulacao manual de BOT_VALIDATION_LABELS_FILE com a decisao de
count_bots_per_period.py gravada em BOT_VALIDATION_SAMPLE_FILE.

Para cada artefato e cada periodo, calcula acuracia, precisao e recall da
classificacao, alem dos valores esperados de uma adivinhacao aleatoria
(cara ou coroa para cada artefato): recall e acuracia de 50% e precisao igual
a proporcao de bots na amostra. Reporta tambem os valores das 15 amostras em
conjunto. O resultado e impresso e salvo em BOT_VALIDATION_RESULTS_FILE.
"""
import pandas as pd

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    BOT_VALIDATION_SAMPLE_FILE,
    BOT_VALIDATION_LABELS_FILE,
    BOT_VALIDATION_RESULTS_FILE
)

VALID_LABELS = {'bot': True, 'humano': False}


def ratio(numerator, denominator):
    """Divide em percentual, retornando None quando o denominador e zero."""
    return round(100 * numerator / denominator, 1) if denominator else None


def metrics(df):
    """Calcula as metricas de uma amostra a partir das colunas 'metodo' e 'manual'."""
    tp = int((df['metodo'] & df['manual']).sum())
    fp = int((df['metodo'] & ~df['manual']).sum())
    fn = int((~df['metodo'] & df['manual']).sum())
    tn = int((~df['metodo'] & ~df['manual']).sum())
    total = len(df)
    return {
        'n': total,
        'VP': tp, 'FP': fp, 'FN': fn, 'VN': tn,
        'Acuracia (%)': ratio(tp + tn, total),
        'Precisao (%)': ratio(tp, tp + fp),
        'Recall (%)': ratio(tp, tp + fn),
        'Aleatoria: acuracia (%)': 50.0,
        'Aleatoria: precisao (%)': ratio(tp + fn, total),
        'Aleatoria: recall (%)': 50.0,
    }


def main():
    df_sample = pd.read_excel(BOT_VALIDATION_SAMPLE_FILE, sheet_name='amostra')
    df_labels = pd.read_excel(BOT_VALIDATION_LABELS_FILE)

    df_labels['rotulo'] = df_labels['rotulo'].astype(str).str.strip().str.lower()
    invalid = df_labels[~df_labels['rotulo'].isin(VALID_LABELS)]
    if not invalid.empty:
        print(f"{len(invalid)} linhas sem rotulo valido ('bot' ou 'humano') em '{BOT_VALIDATION_LABELS_FILE}':")
        print(invalid[['Tipo', 'Autor', 'rotulo']].to_string(index=False))
        return

    manual = {(kind, author): VALID_LABELS[label]
              for kind, author, label in zip(df_labels['Tipo'], df_labels['Autor'], df_labels['rotulo'])}
    df_sample['manual'] = [manual[(kind, str(author))] for kind, author in zip(df_sample['Tipo'], df_sample['author'])]
    df_sample['metodo'] = df_sample['metodo'].astype(bool)

    rows = []
    for (artifact, period), group in df_sample.groupby(['Artefato', 'Periodo'], sort=False):
        rows.append({'Artefato': artifact, 'Periodo': period, **metrics(group)})
    rows.append({'Artefato': 'Todas as amostras', 'Periodo': '-', **metrics(df_sample)})
    results = pd.DataFrame(rows)

    print()
    print('=' * 72)
    print('VALIDACAO DA CLASSIFICACAO DE CONTAS AUTOMATIZADAS')
    print('=' * 72)
    print(results.fillna('N/A').to_string(index=False))

    results.to_excel(BOT_VALIDATION_RESULTS_FILE, index=False)
    print()
    print(f"Resultados salvos em '{BOT_VALIDATION_RESULTS_FILE}'.")


if __name__ == '__main__':
    main()
