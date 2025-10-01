import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from prophet import Prophet
import os

def cargar_excel():
    filepath = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
    if not filepath:
        return
    try:
        df = pd.read_excel(filepath)
        if df.shape[1] < 3:
            messagebox.showerror("Error", "El archivo debe tener al menos 3 columnas: fecha, sku, unidades vendidas.")
            return
        sku_list = df.iloc[:,1].unique().tolist()
        sku_combo['values'] = sku_list
        sku_combo.set('')
        app.df = df
        app.filepath = filepath
        messagebox.showinfo("Archivo cargado", f"Archivo cargado correctamente. {len(sku_list)} SKUs encontrados.")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo leer el archivo: {e}")

def pronosticar():
    if not hasattr(app, 'df'):
        messagebox.showerror("Error", "Primero cargue un archivo Excel.")
        return
    sku = sku_combo.get()
    if not sku:
        messagebox.showerror("Error", "Seleccione un SKU.")
        return
    df = app.df
    df_sku = df[df.iloc[:,1] == sku].copy()
    if df_sku.empty:
        messagebox.showerror("Error", "No hay datos para el SKU seleccionado.")
        return
    # Prophet requiere columnas 'ds' y 'y'
    df_sku['ds'] = pd.to_datetime(df_sku.iloc[:,0])
    df_sku['y'] = df_sku.iloc[:,2]
    model = Prophet()
    model.fit(df_sku[['ds','y']])
    # Generar fechas para el siguiente año
    last_date = df_sku['ds'].max()
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=365, freq='D')
    future = pd.DataFrame({'ds': future_dates})
    forecast = model.predict(future)
    # Preparar el DataFrame de salida
    output = pd.DataFrame({
        df.columns[0]: forecast['ds'],
        df.columns[1]: sku,
        df.columns[2]: forecast['yhat'].round().astype(int)
    })
    # Guardar el archivo
    out_path = os.path.splitext(app.filepath)[0] + f'_forecast_{sku}.xlsx'
    output.to_excel(out_path, index=False)
    messagebox.showinfo("Pronóstico generado", f"Archivo guardado: {out_path}")

app = tk.Tk()
app.title("Pronóstico de ventas con Prophet")
app.geometry("400x250")

frame = tk.Frame(app)
frame.pack(pady=20)

btn_cargar = tk.Button(frame, text="Cargar Excel", command=cargar_excel)
btn_cargar.grid(row=0, column=0, padx=10)

sku_combo = ttk.Combobox(frame, state="readonly", width=30)
sku_combo.grid(row=0, column=1, padx=10)

btn_forecast = tk.Button(app, text="Generar pronóstico", command=pronosticar)
btn_forecast.pack(pady=20)

app.mainloop()
