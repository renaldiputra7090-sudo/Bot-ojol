import telebot, csv, os
from datetime import datetime

TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)
DATA_FILE = "data_ojol.csv"

def baca_data():
    data=[]
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, newline='', encoding='utf-8') as f:
            import csv as csv2
            reader = csv2.DictReader(f)
            for row in reader: data.append(row)
    return data

def simpan_data(tipe, nominal, ket):
    ada = os.path.exists(DATA_FILE)
    with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['tanggal','tipe','nominal','ket'])
        if not ada: w.writeheader()
        w.writerow({'tanggal': datetime.now().strftime('%Y-%m-%d %H:%M'), 'tipe': tipe, 'nominal': nominal, 'ket': ket})

def fmt(n): return f"Rp {int(n):,}".replace(',', '.')

def hitung_hari():
    data=baca_data(); hari=datetime.now().strftime('%Y-%m-%d')
    m=sum(int(d['nominal']) for d in data if d['tanggal'].startswith(hari) and d['tipe']=='masuk')
    k=sum(int(d['nominal']) for d in data if d['tanggal'].startswith(hari) and d['tipe']=='keluar')
    return m,k

def hitung_bulan():
    data=baca_data(); bln=datetime.now().strftime('%Y-%m')
    m=sum(int(d['nominal']) for d in data if d['tanggal'].startswith(bln) and d['tipe']=='masuk')
    k=sum(int(d['nominal']) for d in data if d['tanggal'].startswith(bln) and d['tipe']=='keluar')
    return m,k

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m, "Halo Ardhi! 🛵\nKetik:\nmasuk 50000 goride\nkeluar 20000 bensin\n\n/saldo - cek saldo\n/laporan - laporan bulan\n/export - download Excel\n/target 200000 - set target")

@bot.message_handler(commands=['saldo'])
def saldo(m):
    a,b=hitung_hari(); bot.reply_to(m, f"📊 Saldo Hari Ini\nMasuk: {fmt(a)}\nKeluar: {fmt(b)}\nSisa: {fmt(a-b)}")

@bot.message_handler(commands=['laporan'])
def laporan(m):
    a,b=hitung_bulan(); bot.reply_to(m, f"📅 Bulan Ini\nMasuk: {fmt(a)}\nKeluar: {fmt(b)}\nBersih: {fmt(a-b)}")

@bot.message_handler(commands=['target'])
def target(m):
    try:
        t=m.text.split()[1]
        open('target.txt','w').write(t)
        bot.reply_to(m, f"🎯 Target diset: {fmt(t)}")
    except: bot.reply_to(m, "Caranya: /target 200000")

@bot.message_handler(commands=['export'])
def export(m):
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE,'rb') as f: bot.send_document(m.chat.id, f, caption="File Excel kamu")
    else: bot.reply_to(m, "Belum ada data.")

@bot.message_handler(func=lambda m: True)
def catat(m):
    teks=m.text.lower().strip(); parts=teks.split()
    if len(parts)<2 or parts[0] not in ['masuk','keluar']:
        bot.reply_to(m, "Contoh: masuk 50000 goride"); return
    tipe=parts[0]; nominal=int(parts[1].replace('k','000').replace('rb','000'))
    ket=' '.join(parts[2:]) if len(parts)>2 else tipe
    simpan_data(tipe,nominal,ket); a,b=hitung_hari()
    pesan_t=""
    if os.path.exists('target.txt'):
        target=int(open('target.txt').read()); kurang=target-(a-b)
        pesan_t=f"\n🎯 Kurang {fmt(kurang)} lagi buat target" if kurang>0 else f"\n🎉 TARGET TERCAPAI!"
    icon="✅" if tipe=='masuk' else "💸"
    bot.reply_to(m, f"{icon} {tipe.capitalize()} {fmt(nominal)} - {ket}\nSaldo hari ini: {fmt(a-b)}{pesan_t}")

print("Bot jalan...")
bot.infinity_polling()
