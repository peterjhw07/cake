import FreeSimpleGUI as sg
import os.path
import pandas as pd
import textwrap
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from cake.fitting import ode_solver
from cake.plot.conc_vs_time import plot_conc_vs_time


def draw_figure(canvas, figure):
    figure_canvas_agg = FigureCanvasTkAgg(figure, canvas)
    figure_canvas_agg.draw()
    figure_canvas_agg.get_tk_widget().pack(side='top', fill='both')
    return figure_canvas_agg


def app_run(data):
    fig_canvas_agg = []

    exp_t_rows = list(range(0, len(data.t_add), int(max(1, data.inc))))
    t_df = pd.DataFrame(data.t, columns=['Time / ' + data.time_unit])
    exp_conc_headers = [data.spec_name[i] + ' exp. conc. / ' + data.conc_unit
                          for i in range(data.num_spec) if data.col[i] is not None]
    fit_conc_headers = [i + ' fit conc. / ' + data.conc_unit for i in data.spec_name]
    exp_conc_df = pd.DataFrame(data.exp_conc, columns=exp_conc_headers)
    temp_df = pd.DataFrame(data.temp, columns=['Temperature / K'])

    sg.theme('LightBrown2')

    param_column = [
        [sg.Text("Fit Simulator", font='Any 18')],
    ]

    # Add k parameter inputs
    if len(data.k_lim) > 0:
        param_column.append([sg.Text("k")])
        print(data.k_lim)
        for k in range(len(data.k_lim)):
            if isinstance(data.k_lim[k][0], (list, tuple)) and len(data.k_lim[k][0]) > 1:
                k_val = data.k_lim[k][0][0]
            else:
                k_val = data.k_lim[k][0]
            param_column.append([sg.Text(f"{k+1}"), sg.InputText(size=(5, 1), key=f"-param-k-{k}-",
                                                                 default_text=str(k_val), enable_events=True)])

    # Add ord parameter inputs
    if len(data.ord_lim) > 0:
        param_column.append([sg.Text("Orders")])
        for ord in range(data.num_spec):
            param_column.append([sg.Text(f"{ord+1}"), sg.InputText(size=(5, 1), key=f"-param-ord-{ord}-", enable_events=True)])

    # Add pois parameter inputs
    if len(data.pois_lim) > 0:
        param_column.append([sg.Text("Poisoning")])
        for pois in range(data.num_spec):
            param_column.append([sg.Text(f"{pois+1}"), sg.InputText(size=(5, 1), key=f"-param-pois-{pois}-", enable_events=True)])

    param_column.append([sg.Button('Submit/Update', key="-SUBMIT-")])

    image_viewer_column = [
        [sg.Text('Plot', font=("Arial", 12, ' underline'))],
        [sg.Frame("Frame", [[sg.Canvas(key='-CANVAS-', expand_x=True, expand_y=True)]], size=(800, 800))],
        [sg.Text('\u00A9 Peter J. H. Williams')]
    ]

    layout = [
        [
            sg.Column(param_column),
            sg.VSeperator(),
            sg.Column(image_viewer_column),
        ]
    ]

    window = sg.Window("Fit Simulator", layout, resizable=True, finalize=True)

    while True:
        event, values = window.read()
        if event == "Exit" or event == sg.WIN_CLOSED:
            break
        # Folder name was filled in, make a list of files in the folder
        print(event)
        if event == "-SUBMIT-":
            sg.Popup('Error detected. Please refer to operating manual.')
        if 'param' in event:
            try:
                print(data.k_lim)
                k_lim = [[float(values[f"-param-k-{k}-"])] for k in range(len(data.k_lim))]
                print(k_lim)
                ord_lim = data.ord_lim
                # ord_lim = [f"-param-k-{k}-" for k in range(data.num_spec)]
                fit_conc = ode_solver.eq_sim_gen(data.t_split, exp_t_rows, data.mol0, data.stoich, data.stoich_loc,
                                                 data.disc_event, data.cont_event, k_lim, ord_lim,
                                                 data.ord_loc, data.var_locs, [], data.fit_param_locs,
                                                 data.rate_eq, data.ode_func, data.rate_method, data.rtol, data.atol)
                fit_conc_df = pd.DataFrame(fit_conc, columns=fit_conc_headers)
                fig, _ = plot_conc_vs_time(t_df, exp_conc_df=exp_conc_df, fit_conc_df=fit_conc_df, temp_df=temp_df,
                                           show_asp='all', time_unit='time_unit',
                                           conc_unit='moles_unit volume_unit$^{-1}$', conc_axis_label='Concentration',
                                           method='sep', f_format='svg', save_to='', return_fig=True, return_img=True,
                                           transparent=False)
                if fig_canvas_agg: fig_canvas_agg.get_tk_widget().forget()
                fig_canvas_agg = draw_figure(window['-CANVAS-'].TKCanvas, fig)
            except:
                sg.popup('Error detected. Please refer to operating manual.')

    window.close()


if __name__ == "__main__":
    k_lim = []
    ord_lim = []
    pois_lim = []
    app_run(k_lim, ord_lim, pois_lim)
