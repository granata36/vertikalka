"""
калькулятор вертикалки по геодезии
сделано не для продажи с большим количеством любви и макорон



как пользоаться ?
внести начальные данные в start_data и запустить



известна проблема при отрицательном tg (если tg отрицателен
то sin и cos имеют разные знаки => посчитанные Dx и Dy будут
иметь разные знаки)


криво неэфективно но выполняет поставленную задачу
однажды*
- доработка Table и вынесение класса в отдельный модуль
- доработка gms до класс Angle и вынесение в отдельный модуль
- замена циклов py на более быстрые способы из numpy
- адекватная документация и адекватные именна пременных
- замена бесполезных коментариев на адекватные
"""
import numpy as np
import re
import pandas

start_data = {
    "X_A"  : 00000.00,      #
    "X_ПП1": 00000.00,      #
    "X_ПП2": 00000.00,      #

    "Y_A"  : 00000.00,      #
    "Y_ПП1": 00000.00,      #
    "Y_ПП2": 00000.00,      # 

    "alpha_AB": [0, 0, 0],# градусы минуты секунды
    "d_AB"    : 0      ,   # метры
    "d_BC"    : 0          # метры
}



t1k = {
    "alpha"     : 0,
    "beta"      : 1,
    "alpha 12"  : 2,
    "d 12"      : 3,
    "cos"       : 4,
    "dx 12"     : 5,
    "x 1"       : 6,
    "x 2"       : 7,
    "sin"       : 8,
    "dy 12"     : 9,
    "y 1"       : 10,
    "y 2"       : 11,


    "AB": 0,
    "BC": 1,
    "CD": 2,
    "DA": 3,

    # ?
    # None: None 
}
t2k = {
    "x2" : 0,
    "x1" : 1,
    "dx" : 2,
    "y2" : 3,
    "y1" : 4,
    "dy" : 5,
    "tg" : 6,
    "r"  : 7,
    "a"  : 8, 
    "cos": 9, 
    "Dx" : 10, 
    "sin": 11, 
    "Dy" : 12,

    "p1p2": 0,
    "p1a": 1,
    "p1b": 2,
    "p1c": 3,
    "p1d": 4,
    "p2p1": 5,
    "p2a": 6,
    "p2b": 7,
    "p2c": 8,
    "p2d": 9
}

def sin(rad) -> float:
    "np.sin но с округлением до 6 ифр после запятой"
    return np.sin(rad) * 10**6//1/10**6
def cos(rad) -> float:
    "np.cos но с округлением до 6 ифр после запятой"
    return np.cos(rad) * 10**6//1/10**6

angle     = tuple[int, int, int]
angle_gms = tuple[int, int, int] | list[int]
def rad_to_gms(angle_float:float) -> list[int]:
    g = np.rad2deg(angle_float)
    s = g*3600
    g = s//3600
    m = s//60 - g*60
    s = s - m*60 - g*3600
    return [int(g), int(m), int(s)]

def gms_to_float(gms:angle_gms) -> float:
    return gms[0] + gms[1]/60 + gms[2]/3600
def gms_sin(gms:angle_gms)      -> float:
    var = sin(gms_to_rad(gms))
    return var
def gms_cos(gms:angle_gms)      -> float:
    var = cos(gms_to_rad(gms))
    return var
def rumb_to_mtg(atg:list[int]|tuple[int, int, int], dx:float, dy:float):
    a = [0, 0, 0]
    if dx > 0 and dy > 0:
        a = atg
    elif dx < 0 and dy < 0:
        a = gms_sum([180, 0, 0], atg)    
    elif dx < 0 and dy > 0:
        a = gms_sub(atg, [180, 0, 0])
    elif dx > 0 and dy < 0:
        a = gms_sub([360, 0, 0], atg)
    else:
        raise ValueError("чта")
    # костыль
    #while a[0] < 0 or a[1] < 0 or a[2] <0:
    #    a = gms_sum(a, [360, 0, 0])
    return a


def gms_to_s(gms:angle_gms)     -> np.int32:
    # int (16) не всегда хавтает(
    g, m, s = gms
    st  = np.int32(s)
    st += np.int32(m)*60
    st += np.int32(g)*3600
    return st
def gms_to_rad(gms)             -> float:
    return np.deg2rad(gms_to_float(gms))

def gms_sum(gms1:angle_gms, gms2:angle_gms) -> angle_gms:
    # int (16) не всегда хавтает(
    s1 = np.int32(gms_to_s(gms1))
    s2 = np.int32(gms_to_s(gms2))

    s = s1 + s2
    if s == 0:
        return (0, 0, 0)
    
    z = int(abs(s)//s)
    s = abs(s)
    
    m = s // 60
    s = s %  60
    
    g = m // 60
    m = m %  60

    g = g % 360

    return np.array([g*z, m*z, s*z])
def gms_sub(gms1:angle_gms, gms2:angle_gms) -> angle_gms:
    gms2 = -gms2[0], -gms2[1], -gms2[2]
    return gms_sum(gms1, gms2) 

def gms_str(gms:angle_gms) -> str:
    text = "["
    numbs:list[str] = re.findall(r"[0-9]+", str(gms))
    for i in range(len(numbs.copy())):
        n  = numbs[i]
        text += n + " "*(6 - len(n))
    text = text.strip()
    text += "]"
    return text

class Table:
    "таблиа из float и углов формата gms"
    array  : np.ndarray
    keys   : dict[str, int]
    angls  : np.ndarray
    angls_line: list[int]

    colums_str: list[str]
    rows_str  : list[str]

    def __init__(self, zise:tuple[int, int], angls_line:list[int],
                 keys:dict[str, int],
                 colums_str:list[str],rows_str:list[str]):
        self.keys       = keys
        self.angls_line = angls_line
        zise_angls = len(angls_line), zise[1], 3

        self.array = np.zeros(zise, np.float32)
        self.angls = np.zeros(zise_angls, np.int16)
        self.colums_str = colums_str
        self.rows_str   = rows_str

    def __repr__(self) -> str:
        text  = ""
        
        text += " "*4 + "углы:"   + "\n"
        r1 = range(len(self.angls))
        r2 = range(len(self.angls[0]))
        "[255   255   255]"
        for i1 in r1:
            for i2 in r2:
                text += gms_str(self.angls[i1, i2])
            text += "\n"
            #    buf   = str(self.angls[i1, i2])
            #    buf  += " "* (17-len(buf))
            #    text += buf + " "
        
        #text += str(self.angls)   + "\n"
        text += " "*4 + "массив:" + "\n"
        text += str(self.array)   + "\n"
        return text
    def obsidian(self) -> str:
        "выводит красивую табличку для obsidian *однажды"
        text: str
        buf:  list[str]         = list()
        buf1: list[str]         = list()

        x_max = len(self.array)
        y_max = len(self.array[0])
        # for y in range(y_max):
        #     for x in range(x_max):
        #         buf.append(str(self[x, y]))
        #     buf1.append(" | ".join(buf))
        #     buf = list()
        #buf1 = [" | ".join(i) for i in buf]
        for i in range(len(self.array)):
            for ii in self[i].flat():
                buf.append(str(ii))
            buf1.append(buf)
            buf = list()
        buf1 = [" | ".join(i) for i in buf]

        text ="| " + "|\n| ".join(buf1) + " |"
        text = text.replace("\n", "\n|" + "---|"*y_max+"\n", 1)
        
        return text

    # def md(self) -> str:
    #     "красиая md табличка"
    #     n_rows, n_coloms  = self.array.shape
    #     df = pandas.DataFrame(index=self.rows_str, columns=self.colums_str)
    #     for x in range(n_rows):
    #         for y in range(n_coloms):
    #             item = self[x, y]
    #             if isinstance(item, (list, tuple)):
    #                 item = str(item)
    #             df.iat[x, y] = item 
        
    #     return df.to_markdown()
    def md(self) -> str:
        "красиая md табличка"
        n_rows, n_coloms  = self.array.shape
        df = pandas.DataFrame(index=self.rows_str,
                              columns=self.colums_str)
        for x in range(n_rows):
            for y in range(n_coloms):
                item = self[x, y]
                if isinstance(item, (float, np.float32, np.float64)):
                    # боже храни костыли
                    #                       tg
                    if abs(item) < 1 or ("tg" in self.keys and x == 6):
                        df.iat[x, y] = f"{item:.6f}"
                    else:           df.iat[x, y] = f"{item:.2f}"
                elif hasattr(item, '__str__'):
                    df.iat[x, y] = str(item)
                # возмможно стоит выбрасывать ошибку
                else:
                    df.iat[x, y] = "ERROR"
        return df.to_markdown()
    def shape(self) -> tuple[int, int]:
        return self.array.shape

    def _key_to_index(self, key:str|int|
                    tuple[str, str]|
                    tuple[str, int]|
                    tuple[int, str]|
                    tuple[int, int]|
                    list [str, int]|
                    slice,
                    times = 0
                    ) -> list[None, int]: # не более дух элементов
        if   isinstance(key, int):
            return [key, None]
        elif isinstance(key, str):
            return [self.keys[key], None]
        # t1[2:3]
        elif isinstance(key, slice):
            start = key.start
            stop  = key.stop
            step  = key.step

            # if times > 1:
            #     raise ValueError(f"ожидался разрез с ключами но получен разрез из {type(start), type(stop), type(step)}")
            start = self._key_to_index(start, 1)[0]
            stop  = self._key_to_index(stop,  1)[0]
            step  = self._key_to_index(step,  1)[0]
            return [slice(start, stop, step), None]
        elif isinstance(key, (tuple, list)):
            if len(key) != 2:
                raise ValueError(f"ожидается list|tuple из 2 элементов но получен из {len(key)} элементов")
            if times != 0:
                raise ValueError("ожидается list|tuple без вложенных list|tuple")
            
            return self._key_to_index(key[0], 1)[0], self._key_to_index(key[1], 1)[0]
        elif key is None:
            return [None, None]
        else:
            raise TypeError(f"ожидается str|int или tuple|list из двух str|int но получен {type(key)}")
    def _index_to_angle_index(self, key:list[str, int]):
        if key[0] != None: key = self.angls_line.index(key[0]), key[1]
        # if key[1] != None: key[1] = self.angls_line.index(key[1])
        return key
    
    def __getitem__(self, key) -> float|list[int]|np.ndarray:
        key = self._key_to_index(key)
        if key[0] is None:
            # даём все столбцы
            return self.array[*key] + self.angls[*key]
        elif key[0] in self.angls_line:
            key = self._index_to_angle_index(key)
            return self.angls[*key]
        else:
            return self.array[*key]
    def __setitem__(self, key, value:float|angle):
        key = self._key_to_index(key)
        if key[0] is None:
            # изменяем только столбцы
            self.array[*key] = value
            self.angls[*key] = value
        elif key[0] in self.angls_line:
            key = self._index_to_angle_index(key)
            self.angls[*key] = value
        else:
            self.array[*key] = value


def calc_table1() -> Table:
    colums = [i for i in t1k.keys() if     i.startswith(("A", "B", "C", "D"))]
    rows   = [i for i in t1k.keys() if not i.startswith(("A", "B", "C", "D"))]
    t1 = Table((12, 4), list(range(3)), t1k, colums, rows)
    t1["beta"] = [90, 0, 0]

    t1["alpha 12", 0] = start_data["alpha_AB"]
    t1["d 12",     0] = start_data["d_AB"]
    t1["x 1",      0] = start_data["X_A"]
    t1["y 1",      0] = start_data["Y_A"]


    
    t1["d 12",     2] = start_data["d_AB"]
    t1["d 12",     1] = start_data["d_BC"]
    t1["d 12",     3] = start_data["d_BC"]


    for i in range(3):
        a1 = t1["alpha 12", i]
        t1["alpha",    i+1] = a1
        t1["alpha 12", i+1] = gms_sum(a1, [90, 0, 0])


    for i in range(4):
        # сделать более строгим ?
        # .get_angle(), get_value()
        alpha_12: list[int]
        alpha_12 = t1["alpha 12", i]

        d  = t1["d 12", i]
        x1 = t1["x 1" , i]
        y1 = t1["y 1" , i]

        cos = gms_cos(alpha_12)
        sin = gms_sin(alpha_12)
        t1["cos", i] = cos
        t1["sin", i] = sin
        
        dx  = d*cos
        dy  = d*sin
        t1["dx 12" , i] = dx
        t1["dy 12" , i] = dy
        
        x2  = x1+dx
        y2  = y1+dy
        t1["x 2", i] = x2        
        t1["y 2", i] = y2

        if i != 3:
            t1["x 1", i+1] = x2
            t1["y 1", i+1] = y2


    #print(t1)
    #print(t1[1, 1])
    return t1
def calc_table2(t1:Table) -> Table:
    colums = [i for i in t2k.keys() if     i.startswith("p")]
    rows   = [i for i in t2k.keys() if not i.startswith("p")]
    t2 = Table((13, 10), [7, 8], t2k, colums, rows)

    # вставляем координаты пп1 пп2
    t2["x1", "p1p2":"p2p1"] = start_data["X_ПП1"]
    t2["y1", "p1p2":"p2p1"] = start_data["Y_ПП1"]

    t2["x1", "p2p1":] = start_data["X_ПП2"]
    t2["y1", "p2p1":] = start_data["Y_ПП2"]

    t2["x2", "p1p2"]  = start_data["X_ПП2"]
    t2["x2", "p2p1"]  = start_data["X_ПП1"]

    t2["y2", "p2p1"] = start_data["Y_ПП1"]
    t2["y2", "p1p2"] = start_data["Y_ПП2"]

    # методично вставляем координаты ABCD
    #сначала x
    t2["x2", "p1a"]  = t1["x 2", "DA"]
    t2["x2", "p2a"]  = t1["x 2", "DA"]
    t2["y2", "p1a"]  = t1["y 2", "DA"]
    t2["y2", "p2a"]  = t1["y 2", "DA"]

    t2["x2", "p1b"]  = t1["x 2", "AB"]
    t2["x2", "p2b"]  = t1["x 2", "AB"]
    t2["y2", "p1b"]  = t1["y 2", "AB"]
    t2["y2", "p2b"]  = t1["y 2", "AB"]

    t2["x2", "p1c"]  = t1["x 2", "BC"]
    t2["x2", "p2c"]  = t1["x 2", "BC"]
    t2["y2", "p1c"]  = t1["y 2", "BC"]
    t2["y2", "p2c"]  = t1["y 2", "BC"]

    t2["x2", "p1d"]  = t1["x 2", "CD"]
    t2["x2", "p2d"]  = t1["x 2", "CD"]
    t2["y2", "p1d"]  = t1["y 2", "CD"]
    t2["y2", "p2d"]  = t1["y 2", "CD"]

    # сделать парные индексы ("p1, p2") вместо "p1p2"
    # сделать 'смещение' "p1p2" + 3


    t2["dx"] = t2["x2"] - t2["x1"]
    t2["dy"] = t2["y2"] - t2["y1"]
    
    # тут ли
    t2["tg"] = abs(t2["dy"] / t2["dx"])

    row_max, colum_max = t2.shape()
    for colum in range(colum_max):
        tg = t2["tg", colum]
        # какой нахуй rad_to_gms(abs(np.atan(tg)))
        # каким образом
        
        # atg  = (rad_to_gms(abs(np.atan(tg))))
        # ненужная логика оказалась нужной

        # знак tg не имеет значения
        # Dx и Dy 


        
        atg  = (rad_to_gms(np.atan(tg)))
        

        t2["r",   colum] = atg # радианы
        t2["a",   colum] = rumb_to_mtg(atg, t2["dx", colum], t2["dy", colum])
        t2["cos", colum] = np.cos(gms_to_rad(atg))
        t2["sin", colum] = np.sin(gms_to_rad(atg))

    t2["Dx"] = t2["dx"]/t2["cos"]
    t2["Dy"] = t2["dy"]/t2["sin"]

    return t2

def calc_r_angle(t2:Table):
    "разбивочные углы"
    text = ""
    rows = "a b c d".split(" ")

    pl = ["p1p2", "p2p1"]
    for i in range(len(rows)*2):
        # хаха
        text += f"Beta_{i+1} = "
        p  = pl[i//4]
        pa = pl[i//4][:2]+rows[i%4]
        alpha1 = t2["a", p ]
        alpha2 = t2["a", pa]
        text += f"360 - ({p} - {pa}) = "
        text += f"360 - ({alpha1} - {alpha2}) = "
        text += str(gms_sub(alpha1, alpha2)) + "\n"

    return text


if __name__ == "__main__":
    t1 = calc_table1()
    t2 = calc_table2(t1)
    r_angle = calc_r_angle(t2)
    
    #print(t1)
    #print(t2)
    print(t1.md())
    print("\n"*3)
    print(t2.md())
    print("\n"*3)
    print(r_angle)
    # print(t2["a", "p1p2"])
    # print(t2["p1p2", "a"])

    print(rumb_to_mtg([10, 0, 10], 1, 1))
    print(rumb_to_mtg([10, 0, 10], -1, 1))
    print(rumb_to_mtg([10, 0, 10], 1, -1))
    print(rumb_to_mtg([10, 0, 10], -1, -1))
