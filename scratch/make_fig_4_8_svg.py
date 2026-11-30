import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.fonttype'] = 'path'
matplotlib.rcParams['font.sans-serif'] = 'DejaVu Sans'
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['mathtext.fontset'] = 'dejavusans'

import matplotlib.pyplot as plt
import numpy as np

def generate_svg(output_path):
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 8.2), dpi=300)
    fig.patch.set_facecolor('#ffffff')

    # Dati campionari base (10 punti regolari)
    x_base = np.array([1.0, 1.4, 1.8, 2.2, 2.7, 3.2, 3.7, 4.1, 4.5, 5.0])
    noise = np.array([0.15, -0.20, 0.10, -0.12, 0.22, -0.18, 0.12, -0.08, 0.15, -0.10])
    y_base = 1.0 + 0.85 * x_base + noise

    # Retta di regressione corretta (sui punti regolari)
    p_clean = np.polyfit(x_base, y_base, 1)

    x_line = np.linspace(0.5, 9.2, 200)
    y_line_clean = np.polyval(p_clean, x_line)

    # 4 Casi
    # (a) Dati regolari
    # (b) Outlier semplice (x vicino alla media, target anomalo)
    x_out = np.append(x_base, 3.0)
    y_out = np.append(y_base, 6.2)
    p_out = np.polyfit(x_out, y_out, 1)
    y_line_out = np.polyval(p_out, x_line)

    # (c) High-Leverage Point (x estremo, target allineato)
    x_hlp = np.append(x_base, 8.5)
    y_hlp = np.append(y_base, np.polyval(p_clean, 8.5))
    p_hlp = np.polyfit(x_hlp, y_hlp, 1)
    y_line_hlp = np.polyval(p_hlp, x_line)

    # (d) High Influential Point (x estremo, target discordante)
    x_hif = np.append(x_base, 8.5)
    y_hif = np.append(y_base, 1.5)
    p_hif = np.polyfit(x_hif, y_hif, 1)
    y_line_hif = np.polyval(p_hif, x_line)

    c_blue = '#2563EB'
    c_red = '#DC2626'
    c_green = '#16A34A'

    panels = [
        {
            'ax': axes[0, 0],
            'title': "Punto Regolare",
            'x_pts': x_base,
            'y_pts': y_base,
            'special_pt': None,
            'line_clean': y_line_clean,
            'line_dirty': None,
        },
        {
            'ax': axes[0, 1],
            'title': "Outlier Semplice",
            'x_pts': x_base,
            'y_pts': y_base,
            'special_pt': (3.0, 6.2),
            'line_clean': y_line_clean,
            'line_dirty': y_line_out,
        },
        {
            'ax': axes[1, 0],
            'title': "High-Leverage Point (HLP)",
            'x_pts': x_base,
            'y_pts': y_base,
            'special_pt': (8.5, np.polyval(p_clean, 8.5)),
            'line_clean': y_line_clean,
            'line_dirty': y_line_hlp,
        },
        {
            'ax': axes[1, 1],
            'title': "High Influential Point (HIF)",
            'x_pts': x_base,
            'y_pts': y_base,
            'special_pt': (8.5, 1.5),
            'line_clean': y_line_clean,
            'line_dirty': y_line_hif,
        }
    ]

    for p in panels:
        ax = p['ax']
        ax.set_facecolor('#FFFFFF')
        ax.set_xlim(0, 9.5)
        ax.set_ylim(0, 9.0)

        # Griglia leggera
        ax.grid(True, linestyle='--', alpha=0.35, color='#E2E8F0')

        # Titolo del pannello (solo titolo, nessuna descrizione)
        ax.set_title(p['title'], fontsize=11.5, weight='bold', color='#0F172A', pad=10)

        # Disegna retta corretta (senza anomalia)
        ax.plot(x_line, p['line_clean'], color=c_green, lw=2.2, label='Retta senza punto anomalo' if p == panels[1] else "")

        # Disegna retta influenzata (se presente)
        if p['line_dirty'] is not None:
            ax.plot(x_line, p['line_dirty'], color=c_red, lw=2.2, linestyle='--',
                    label='Retta con punto anomalo' if p == panels[1] else "")

        # Punti regolari
        ax.scatter(p['x_pts'], p['y_pts'], color=c_blue, s=45, zorder=4,
                   edgecolor='#1E40AF', linewidth=0.8, label='Dati regolari' if p == panels[1] else "")

        # Punto anomalo speciale (se presente)
        if p['special_pt'] is not None:
            sx, sy = p['special_pt']
            # Alone circolare sottile intorno al punto per risalto
            ax.scatter(sx, sy, color='#FEE2E2', s=160, zorder=5, edgecolor='#FCA5A5', linewidth=1.0)
            ax.scatter(sx, sy, color=c_red, s=65, zorder=6,
                       edgecolor='#991B1B', linewidth=1.2, label='Punto anomalo' if p == panels[1] else "")

        # Stile assi
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#CBD5E1')
        ax.spines['bottom'].set_color('#CBD5E1')
        ax.tick_params(colors='#64748B', labelsize=8.5)

    # Legenda globale condivisa in alto
    handles, labels = axes[0, 1].get_legend_handles_labels()
    # Ordine chiaro: Dati regolari, Punto anomalo, Retta corretta, Retta influenzata
    order = [2, 3, 0, 1]
    sorted_handles = [handles[i] for i in order]
    sorted_labels = [labels[i] for i in order]

    fig.legend(sorted_handles, sorted_labels, loc='upper center', bbox_to_anchor=(0.5, 0.98),
               ncol=4, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1',
               fontsize=9.5, framealpha=0.95)

    plt.subplots_adjust(top=0.91, bottom=0.06, left=0.07, right=0.96, hspace=0.28, wspace=0.20)
    plt.savefig(output_path, facecolor='#ffffff')
    plt.close()
    print(f"Generated {output_path} successfully.")

if __name__ == '__main__':
    out_svg = "Anno 1/Machine Learning/immagini/fig_4_8_tassonomia_outlier_hlp.svg"
    generate_svg(out_svg)
