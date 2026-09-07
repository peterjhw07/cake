"""Run CAKE"""

# Imports
import cake
import ast
import copy
import cProfile
import os
import numpy as np
import pandas as pd
import timeit
from datetime import date
import re
import pickle


# Function for sorting Excel data into pythonic format.
def input_sort(s):
    if isinstance(s, str):
        return ast.literal_eval(s)
    else:
        return s


def export_Excel(data, file_name, mode, if_sheet_exists, sheet_name):
    data_store_try = False
    while data_store_try is False:
        try:
            if mode == 'a' and not os.path.exists(file_name):
                with pd.ExcelWriter(file_name) as writer:
                    pd.DataFrame().to_excel(writer, index=False)
            with pd.ExcelWriter(file_name, mode=mode, if_sheet_exists=if_sheet_exists) as writer:
                data.to_excel(writer, sheet_name=sheet_name, index=False)
            data_store_try = True
        except PermissionError:
            input('Error! Export file open. Close and then press enter.')
        except OSError:
            file_name = input('Error! Cannot save file into a non-existent folder. '
                                'Input correct file location (do not use r\'\'). \n')
        except:
            print('Unknown error! Check inputs are formatted correctly. Else examine error messages and review code.')


if __name__ == "__main__":
    sim_or_fit = 'fit'
    recover = False
    export_fit_csv = 'n'
    export_fit_excel = 'n'
    export_param = 'y'
    rate_method, rtol, atol, popsize = 'Radau', 1E-6, 1E-9, 15  # Defaults are 'Radau', 1E-3, 1E-6, 15 (1E-6, 1E-9, 20)
    plot_type = 'sep'  # options are 'lone', 'sep', and 'comp'
    output_file = 'C:/Users/Peter/Documents/Postdoctorate_McIndoe/Work/CAKE/Programmes/'

    if 'sim' in sim_or_fit.lower():
        df = pd.read_excel(output_file + 'CAKE_Input.xlsx',
                           sheet_name='Sim_run')
        df.replace('""', None, inplace=True)
        df = df[['Number', 'Description', 'spec_name', 'spec_type', 'stoich', 'rxns', 'mol0', 'vol0',
            'add_sol_conc', 'cont_add_rate', 't_cont_add', 'disc_add_vol', 't_disc_add', 'cont_sub_rate',
            'disc_sub_vol', 't_disc_sub', 'temp0', 'cont_temp_rate', 't_cont_temp', 'rate_eq_type', 'k_lim', 'ord_lim',
            'pois_lim', 't_param', 'rand_fac', 'time_unit', 'conc_unit', 'show_asp', 'pic_save']]

        total = np.empty([len(df), 12], object)
        for i in range(0, len(df)):
            [number, react_type, spec_name, spec_type, stoich, rxns, mol0, vol0,
             add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol, t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub,
             temp0, cont_temp_rate, t_cont_temp, rate_eq_type, k_lim, ord_lim, pois_lim, t_param,
             rand_fac, time_unit, conc_unit, show_asp, pic_save] = df.iloc[i, :]
            print(number, react_type)
            spec_name, spec_type, stoich, rxns, mol0, add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol,\
            t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub, temp0, cont_temp_rate, t_cont_temp, rate_eq_type, \
            k_lim, ord_lim, pois_lim, show_asp, t_param, rand_fac \
                                    = map(input_sort, [spec_name, spec_type, stoich, rxns, mol0,
                                                       add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol,
                                                       t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub, temp0,
                                                       cont_temp_rate, t_cont_temp, rate_eq_type,
                                                       k_lim, ord_lim, pois_lim, show_asp, t_param, rand_fac])
            t_param = tuple(t_param)
            #cProfile.run('print(cake.sim_cake(t_param, spec_type=spec_type, spec_name=spec_name, stoich=stoich, rxns=rxns, mol0=mol0, vol0=vol0, add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate, t_cont_add=t_cont_add, disc_add_vol=disc_add_vol, t_disc_add=t_disc_add, cont_sub_rate=cont_sub_rate, disc_sub_vol=disc_sub_vol, t_disc_sub=t_disc_sub, temp0=temp0, cont_temp_rate=cont_temp_rate, t_cont_temp=t_cont_temp, rate_eq_type=rate_eq_type, k_lim=k_lim, ord_lim=ord_lim, pois_lim=pois_lim, rand_fac=rand_fac))')

            data = cake.sim(t_param, spec_name=spec_name, spec_type=spec_type, stoich=stoich, rxns=rxns, mol0=mol0,
                            vol0=vol0, add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate, t_cont_add=t_cont_add,
                            disc_add_vol=disc_add_vol, t_disc_add=t_disc_add, cont_sub_rate=cont_sub_rate,
                            disc_sub_vol=disc_sub_vol, t_disc_sub=t_disc_sub, temp0=temp0,
                            cont_temp_rate=cont_temp_rate, t_cont_temp=t_cont_temp, rate_eq_type=rate_eq_type,
                            rate_method=rate_method, rtol=rtol, atol=atol, k=k_lim, ord=ord_lim, pois=pois_lim,
                            rand_fac=rand_fac, time_unit=time_unit, conc_unit=conc_unit)

            data.plot_conc_vs_time(show_asp=show_asp, method=plot_type, f_format='png', save_to=pic_save)

            if not rxns and any(term in rate_eq_type.lower() for term in ['standard', 'arrhenius', 'eyring']):
                save_to_replace = pic_save.replace('.png', '_rate_vs_conc.png')
                data.plot_rate_vs_conc(show_asp=show_asp, f_format='png', save_to=save_to_replace)
            if cont_temp_rate and t_cont_temp:
                save_to_replace = pic_save.replace('.png', '_rate_vs_temp.png')
                data.plot_rate_vs_temp(show_asp=show_asp, f_format='png', save_to=save_to_replace)

            export_df = pd.DataFrame(pd.concat((data.t_df, data.fit_conc_df, data.fit_rate_df, data.temp_df), axis=1))
            if 'y' in export_fit_csv:
                export_df.to_csv(output_file + 'CAKE_Results_Sim_' + str(number) + '.txt', index=False)
            if 'y' in export_fit_excel:
                export_Excel(export_df, output_file + 'CAKE_Results_Sim.xlsx', 'a', 'replace', str(number))

    elif 'fit' in sim_or_fit.lower():
        # create dataframe
        df = pd.read_excel(output_file + 'CAKE_Input.xlsx', sheet_name='Fit_run')
        df.replace('""', None, inplace=True)
        df = df[['Number', 'Description',
                 'spec_name', 'spec_type', 'stoich', 'rxns', 't_col', 'col', 'fit_asp', 'mol0', 'mol_end', 'vol0',
                 'add_sol_conc', 'cont_add_rate', 't_cont_add', 'disc_add_vol', 't_disc_add', 'cont_sub_rate',
                 'disc_sub_vol', 't_disc_sub', 'temp0', 'cont_temp_rate', 't_cont_temp', 'temp_col', 'rate_eq_type',
                 'k_lim', 'ord_lim', 'pois_lim', 'tic_col', 'scale_avg_num', 'win', 'inc',
                 'time_unit', 'conc_unit', 'file_name', 'sheet_name', 'pic_save']]

        total = np.empty([len(df), 17], object)
        for i in range(0, len(df)):
            [number, react_type, spec_name, spec_type, stoich, rxns, t_col, col, fit_asp, mol0, mol_end, vol0,
             add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol, t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub,
             temp0, cont_temp_rate, t_cont_temp, temp_col, rate_eq_type, k_lim, ord_lim, pois_lim, tic_col,
             scale_avg_num, win, inc, time_unit, conc_unit, file_name, sheet_name, pic_save] = df.iloc[i, :]
            print(number, react_type)

            #spec_type, fit_asp = map(make_char_tup, [spec_type, fit_asp])
            spec_name, spec_type, stoich, rxns, col, fit_asp, mol0, mol_end, add_sol_conc, cont_add_rate, t_cont_add,\
            disc_add_vol, t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub, temp0, cont_temp_rate, t_cont_temp, temp_col, \
            rate_eq_type, k_lim, ord_lim, pois_lim, = map(input_sort, [spec_name, spec_type, stoich, rxns, col, fit_asp,
                               mol0, mol_end, add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol, t_disc_add,
                               cont_sub_rate, disc_sub_vol, t_disc_sub, temp0, cont_temp_rate, t_cont_temp, temp_col,
                               rate_eq_type, k_lim, ord_lim, pois_lim])
            sheet_name = str(sheet_name)

            # print(spec_type, stoich, t_col, col, fit_asp, mol0, mol_end, vol0, add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol, t_disc_add, k_lim, ord_lim, pois_lim, tic_col, scale_avg_num, win, inc, file_name, sheet_name, pic_save)
            data = cake.import_data(file_name, sheet_name, t_col, col, temp_col)

            starttime = timeit.default_timer()

            if sim_or_fit.lower() == 'fit':
                if not recover:
                    # cProfile.run('print(cake.fit_cake(data, spec_name=spec_name, spec_type=spec_type, stoich=stoich, rxns=rxns, t_col=t_col, col=col, fit_asp=fit_asp, mol0=mol0, mol_end=mol_end, vol0=vol0, add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate, t_cont_add=t_cont_add, disc_add_vol=disc_add_vol,t_disc_add=t_disc_add, cont_sub_rate=cont_sub_rate, disc_sub_vol=disc_sub_vol, t_disc_sub=t_disc_sub, temp0=temp0, cont_temp_rate=cont_temp_rate, t_cont_temp=t_cont_temp, temp_col=temp_col, rate_eq_type=rate_eq_type, rate_method=rate_method, rtol=rtol, atol=atol, k_lim=k_lim, ord_lim=ord_lim, pois_lim=pois_lim, scale_avg_num=scale_avg_num, win=win, inc=inc))')
                    data = cake.fit(data, spec_name=spec_name, spec_type=spec_type, stoich=stoich, rxns=rxns, t_col=t_col,
                                    col=col, fit_asp=fit_asp, mol0=mol0, mol_end=mol_end, vol0=vol0,
                                    add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate, t_cont_add=t_cont_add,
                                    disc_add_vol=disc_add_vol, t_disc_add=t_disc_add, cont_sub_rate=cont_sub_rate,
                                    disc_sub_vol=disc_sub_vol, t_disc_sub=t_disc_sub, temp0=temp0,
                                    cont_temp_rate=cont_temp_rate, t_cont_temp=t_cont_temp, temp_col=temp_col,
                                    rate_eq_type=rate_eq_type, rate_method=rate_method, rtol=rtol, atol=atol,
                                    popsize=popsize, k_lim=k_lim, ord_lim=ord_lim, pois_lim=pois_lim,
                                    scale_avg_num=scale_avg_num, win=win, inc=inc, time_unit=time_unit, conc_unit=conc_unit)
                    with open('fit_output.pkl', 'wb') as outp:
                        pickle.dump(data, outp, pickle.HIGHEST_PROTOCOL)
                    time_taken = timeit.default_timer() - starttime
                    print(data.k_fit, data.k_fit_err, data.ord_fit, data.ord_fit_err,
                            data.pois_fit, data.pois_fit_err, data.rss, data.r2, data.aic, time_taken)

                else:
                    with open('fit_output.pkl', 'rb') as inp:
                        data = pickle.load(inp)

                if data.rss != 'N/A':
                    data.plot_conc_vs_time(show_asp='all', method=plot_type, f_format='png', save_to=pic_save)
                    # data.plot_conc_vs_time(show_asp=['CT-Alkene'], method='lone', f_format='png', save_to=pic_save)

                if data.fit_rate_df is not None and data.fit_rate_df is not [] and not rxns:
                    save_to_replace = pic_save.replace('.png', '_rate_vs_conc.png')
                    data.plot_rate_vs_conc(show_asp='all', f_format='png', save_to=save_to_replace)

            elif 'fit' in sim_or_fit.lower() and 'k' in sim_or_fit.lower():
                if not recover:
                    data = cake.fit_discrete_k(data, spec_name=spec_name, spec_type=spec_type, stoich=stoich, rxns=rxns,
                               t_col=t_col, col=col, fit_asp=fit_asp, mol0=mol0, mol_end=mol_end, vol0=vol0,
                               add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate,
                               t_cont_add=t_cont_add, disc_add_vol=disc_add_vol, t_disc_add=t_disc_add,
                               cont_sub_rate=cont_sub_rate, disc_sub_vol=disc_sub_vol,
                               t_disc_sub=t_disc_sub, temp0=temp0, cont_temp_rate=cont_temp_rate,
                               t_cont_temp=t_cont_temp, temp_col=temp_col, rate_eq_type=rate_eq_type,
                               rate_method=rate_method, rtol=rtol, atol=atol, popsize=popsize, k_num=k_lim,
                               k_inc=50, k_inc_type='a', ord_lim=ord_lim, pois_lim=pois_lim,
                               scale_avg_num=scale_avg_num, win=win, inc=inc, time_unit=time_unit, conc_unit=conc_unit)

                    with open('exp_err_output.pkl', 'wb') as outp:
                        pickle.dump(data, outp, pickle.HIGHEST_PROTOCOL)
                    time_taken = timeit.default_timer() - starttime
                else:
                    with open('exp_err_output.pkl', 'rb') as inp:
                        data = pickle.load(inp)

                data.plot_discrete_var_2d(f_format='png', save_to=pic_save.replace('.png', '_2d.png'), show_asp=['CT-Alkene'], metric='best', cutoff=125, return_fig=False)
                data.plot_discrete_var_3d(method='contour', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_c.png'))
                data.plot_discrete_var_3d(method='exact_contour', metric='R2',
                                          levels=[-1, 0, 0.9, 0.99, 0.995, 0.998, 0.999, 1],
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_ec.png'))
                data.plot_discrete_var_3d(method='3d', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_s.png'))

            else:
                if not recover:
                    data = cake.fit_discrete_order(data, spec_name=spec_name, spec_type=spec_type, stoich=stoich, rxns=rxns,
                                                   t_col=t_col, col=col, fit_asp=fit_asp, mol0=mol0, mol_end=mol_end,
                                                   vol0=vol0, add_sol_conc=add_sol_conc, cont_add_rate=cont_add_rate,
                                                   t_cont_add=t_cont_add, disc_add_vol=disc_add_vol, t_disc_add=t_disc_add,
                                                   cont_sub_rate=cont_sub_rate, disc_sub_vol=disc_sub_vol,
                                                   t_disc_sub=t_disc_sub, temp0=temp0, cont_temp_rate=cont_temp_rate,
                                                   t_cont_temp=t_cont_temp, temp_col=temp_col, rate_eq_type=rate_eq_type,
                                                   rate_method=rate_method, rtol=rtol, atol=atol, popsize=popsize,
                                                   k_lim=k_lim, ord_num=ord_lim, ord_inc=11, pois_lim=pois_lim,
                                                   scale_avg_num=scale_avg_num, win=win, inc=inc, time_unit=time_unit,
                                                   conc_unit=conc_unit)
                    with open('exp_err_output.pkl', 'wb') as outp:
                        pickle.dump(data, outp, pickle.HIGHEST_PROTOCOL)
                    time_taken = timeit.default_timer() - starttime
                else:
                    with open('exp_err_output.pkl', 'rb') as inp:
                        data = pickle.load(inp)

                data.plot_discrete_var_2d(f_format='png', save_to=pic_save.replace('.png', '_2d.png'))
                data.plot_discrete_var_3d(method='contour', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_c.png'))
                data.plot_discrete_var_3d(method='exact_contour', metric='R2', levels=[-1, 0, 0.9, 0.99, 0.995, 0.998, 0.999, 1],
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_ec.png'))
                data.plot_discrete_var_3d(method='3d', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_s.png'))

            export_df = pd.DataFrame(pd.concat((data.t_df, data.exp_conc_df, data.fit_conc_df, data.fit_rate_df, data.temp_df), axis=1))
            if 'y' in export_fit_csv:
                export_df.to_csv(output_file + 'CAKE_Results_Fit_' + str(number) + '.txt', index=False)
            if 'y' in export_fit_excel:
                export_Excel(export_df, output_file + 'CAKE_Results_Fit_25.xlsx', 'a', 'replace', str(number))

            total[i] = [number, react_type, data.k_est, data.k_fit, data.k_fit_err, data.ord_fit, data.ord_fit_err,
                        data.pois_fit, data.pois_fit_err,
                        data.rss, data.r2, data.r2_adj, data.rmse, data.mae, data.aic, data.bic, time_taken]

        if 'y' in export_param:
            export_df = pd.DataFrame({'Number':total[:, 0],'Type': total[:, 1],'k_est':total[:, 2],
                                      'k_fit':total[:, 3], 'k_fit_err':total[:, 4], 'ord_fit':total[:, 5],
                                      'ord_fit_err':total[:, 6], 'pois_fit':total[:, 7], 'pois_fit_err':total[:, 8],
                                      'RSS':total[:, 9], 'R2':total[:, 10], 'R2_adj':total[:, 11],
                                      'RMSE':total[:, 12], 'MAE':total[:, 13],
                                      'AIC':total[:, 14], 'BIC':total[:, 15], 'script_runtime':total[:, 16]})
            export_Excel(export_df, output_file + 'CAKE_Results.xlsx', 'a', 'new', date.today().strftime("%y%m%d"))

    elif 'import' in sim_or_fit.lower():
        # create dataframe
        df = pd.read_excel(output_file + 'CAKE_Input.xlsx', sheet_name='Fit_run')
        df.replace('""', None, inplace=True)

        total = np.empty([len(df), 12], object)
        for i in range(0, len(df)):
            [number, react_type, spec_name, spec_type, stoich, rxns, t_col, col, fit_asp, mol0, mol_end, vol0,
             add_sol_conc, cont_add_rate, t_cont_add, disc_add_vol, t_disc_add, cont_sub_rate, disc_sub_vol, t_disc_sub,
             temp0, cont_temp_rate, t_cont_temp, temp_col, rate_eq_type, k_lim, ord_lim, pois_lim, tic_col,
             scale_avg_num, win, inc, time_unit, conc_unit, file_name, sheet_name, pic_save] = df.iloc[i, :]
            print(number, react_type)

        with open('fit_output.pkl', 'rb') as inp:
            data = pickle.load(inp)

            if data.rss != 'N/A':
                data.plot_conc_vs_time(method=plot_type, f_format='png', save_to=pic_save)

        if 'disc' in sim_or_fit.lower():
            with open('exp_err_output.pkl', 'rb') as inp:
                data = pickle.load(inp)
                data.plot_discrete_var_2d(f_format='png', save_to=pic_save.replace('.png', '_2d.png'))
                data.plot_discrete_var_3d(method='contour', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_c.png'))
                data.plot_discrete_var_3d(method='exact_contour', metric='R2', levels=[-1, 0, 0.9, 0.95, 0.98, 0.99, 0.995, 0.997, 0.998, 0.999],
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_ec.png'))  # [-1, 0, 0.5, 0.8, 0.9, 0.95, 0.98, 0.99, 0.993, 0.995, 0.997]
                data.plot_discrete_var_3d(method='3d', metric='RSS',
                                          f_format='png', save_to=pic_save.replace('.png', '_3d_s.png'))
