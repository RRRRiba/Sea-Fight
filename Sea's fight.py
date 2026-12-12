import random
import pygame

pygame.init()

shirina_okna = 960
vysota_okna = 660
okno = pygame.display.set_mode((shirina_okna, vysota_okna))
pygame.display.set_caption("Морской бой")

# Цвета (RGB)
fon = (20, 35, 55)
ramka = (35, 55, 85)
knopka = (60, 120, 190)
knopka_navedeno = (85, 150, 225)
belyy = (255, 255, 255)
seryy = (170, 180, 195)
krasnyy = (230, 80, 80)
zelenyy = (80, 200, 120)
morskoy = (45, 95, 145)
korabl_cvet = (120, 190, 235)
popal_cvet = (220, 65, 65)
mimo_cvet = (190, 205, 220)
potuplen_cvet = (130, 35, 35)

# Шрифты для текста
shrift_bolshoy = pygame.font.SysFont("Arial", 38, bold=True)
shrift_sredniy = pygame.font.SysFont("Arial", 26, bold=True)
shrift_obychnyy = pygame.font.SysFont("Arial", 20)
shrift_malyy = pygame.font.SysFont("Arial", 18)

# Настройки полей 10x10
razmer_kletki = 34
razmer_polya = 10
nachalo_x_igrok = 70
nachalo_x_vrag = 550
nachalo_y_pole = 205

# Кнопки на разных экранах
kn_igrat = pygame.Rect(330, 220, 300, 50)
kn_pravila = pygame.Rect(330, 290, 300, 50)
kn_rekordy = pygame.Rect(330, 360, 300, 50)
kn_vyhod = pygame.Rect(330, 430, 300, 50)

kn_nazad = pygame.Rect(350, 600, 260, 42)
kn_prodolzhit = pygame.Rect(340, 350, 280, 48)
kn_v_menyu = pygame.Rect(340, 415, 280, 48)
pole_vvoda_imeni = pygame.Rect(260, 220, 440, 50)

kn_pererasstavit = pygame.Rect(70, 600, 180, 42)
kn_igra_v_menyu = pygame.Rect(710, 600, 180, 42)

# Фильтр в таблице рекордов
pole_filtra = pygame.Rect(180, 135, 390, 42)
kn_sbros_filtra = pygame.Rect(590, 135, 190, 42)

# Какие корабли должны быть: один 4-клеточный, два 3-клеточных, три 2-клеточных, четыре 1-клеточных
spisok_korabley = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]
imya_fayla_rekordov = "records.txt"


def sozdat_pustoe_pole():
    # 0 - пусто, 1 - корабль, 2 - мимо, 3 - попал, 4 - потоплен
    pole = []
    for stroka in range(razmer_polya):
        ryad = []
        for stolbec in range(razmer_polya):
            ryad.append(0)
        pole.append(ryad)
    return pole


def mozhno_postavit_korabl(pole, stroka, stolbec, dlina, gorizontalno):
    for shag in range(dlina):
        if gorizontalno:
            s = stroka
            k = stolbec + shag
        else:
            s = stroka + shag
            k = stolbec

        # Проверяем, что не вышли за край поля
        if s < 0 or s >= razmer_polya or k < 0 or k >= razmer_polya:
            return False

        # Проверяем клетки вокруг, чтобы корабли не касались друг друга
        for ds in [-1, 0, 1]:
            for dk in [-1, 0, 1]:
                ns = s + ds
                nk = k + dk
                if 0 <= ns < razmer_polya and 0 <= nk < razmer_polya:
                    if pole[ns][nk] == 1:
                        return False
    return True


def rasstavit_korabli():
    pole = sozdat_pustoe_pole()
    korabli = []  # список кораблей, каждый корабль - список клеток [(строка, столбец), ...]

    for dlina in spisok_korabley:
        postavlen = False
        while not postavlen:
            gorizontalno = random.choice([True, False])
            s = random.randint(0, razmer_polya - 1)
            k = random.randint(0, razmer_polya - 1)
            if mozhno_postavit_korabl(pole, s, k, dlina, gorizontalno):
                kletki_korablya = []
                for shag in range(dlina):
                    if gorizontalno:
                        ns = s
                        nk = k + shag
                    else:
                        ns = s + shag
                        nk = k
                    pole[ns][nk] = 1
                    kletki_korablya.append((ns, nk))
                korabli.append(kletki_korablya)
                postavlen = True

    return pole, korabli


def proverit_potuplen(pole, korabli, stroka, stolbec):
    for korabl in korabli:
        if (stroka, stolbec) in korabl:
            # Если хоть одна клетка корабля ещё не подбита (не 3) — значит, не потоплен
            for ks, kk in korabl:
                if pole[ks][kk] != 3:
                    return False
            # Все клетки подбиты — помечаем корабль как потопленный (4)
            for ks, kk in korabl:
                pole[ks][kk] = 4
            return True
    return False


def vse_korabli_potupleny(korabli, pole):
    for korabl in korabli:
        for ks, kk in korabl:
            if pole[ks][kk] != 4:
                return False
    return True


def hod_bota(pole_igroka, korabli_igroka):
    svobodnye_kletki = []
    for s in range(razmer_polya):
        for k in range(razmer_polya):
            if pole_igroka[s][k] in [0, 1]:
                svobodnye_kletki.append((s, k))

    if len(svobodnye_kletki) == 0:
        return "mimo"

    s, k = random.choice(svobodnye_kletki)
    if pole_igroka[s][k] == 1:
        pole_igroka[s][k] = 3
        if proverit_potuplen(pole_igroka, korabli_igroka, s, k):
            return "potuplen"
        return "popal"
    else:
        pole_igroka[s][k] = 2
        return "mimo"


def sohranit_rekord(imya, ochki, pobeda):
    # Пишем результат в файл построчно: Имя|Очки|Победа/Поражение
    itog = "Победа" if pobeda else "Поражение"
    chistoe_imya = imya.replace("|", " ").strip()
    if chistoe_imya == "":
        chistoe_imya = "Игрок"

    fayl = open(imya_fayla_rekordov, "a", encoding="utf-8")
    fayl.write(chistoe_imya + "|" + str(ochki) + "|" + itog + "\n")
    fayl.close()


def zagruzit_rekordy():
    spisok = []
    try:
        fayl = open(imya_fayla_rekordov, "r", encoding="utf-8")
        for stroka in fayl:
            stroka = stroka.strip()
            if stroka == "":
                continue
            chasti = stroka.split("|")
            if len(chasti) >= 3:
                imya = chasti[0]
                try:
                    ochki = int(chasti[1])
                except ValueError:
                    ochki = 0
                itog = chasti[2]
                spisok.append([imya, ochki, itog])
        fayl.close()
    except FileNotFoundError:
        # Если файла ещё нет, просто вернём пустой список
        pass

    # Сортируем по убыванию очков (простая пузырьковая сортировка, как в школе)
    for i in range(len(spisok)):
        for j in range(len(spisok) - 1):
            if spisok[j][1] < spisok[j + 1][1]:
                spisok[j], spisok[j + 1] = spisok[j + 1], spisok[j]

    return spisok


def narisovat_knopku(pryamougolnik, tekst, mx, my, cvet=knopka, cvet_navedeno=knopka_navedeno):
    if pryamougolnik.collidepoint(mx, my):
        pygame.draw.rect(okno, cvet_navedeno, pryamougolnik, border_radius=6)
    else:
        pygame.draw.rect(okno, cvet, pryamougolnik, border_radius=6)
    pygame.draw.rect(okno, belyy, pryamougolnik, 2, border_radius=6)

    nadpis = shrift_obychnyy.render(tekst, True, belyy)
    okno.blit(nadpis, (pryamougolnik.x + pryamougolnik.width // 2 - nadpis.get_width() // 2,
                      pryamougolnik.y + pryamougolnik.height // 2 - nadpis.get_height() // 2))


def narisovat_pole(pole, start_x, start_y, skryt_korabli):
    for s in range(razmer_polya):
        for k in range(razmer_polya):
            x = start_x + k * razmer_kletki
            y = start_y + s * razmer_kletki
            znachenie = pole[s][k]

            cvet_kletki = morskoy
            if znachenie == 1 and not skryt_korabli:
                cvet_kletki = korabl_cvet
            elif znachenie == 3:
                cvet_kletki = popal_cvet
            elif znachenie == 4:
                cvet_kletki = potuplen_cvet

            pygame.draw.rect(okno, cvet_kletki, (x, y, razmer_kletki, razmer_kletki))
            pygame.draw.rect(okno, belyy, (x, y, razmer_kletki, razmer_kletki), 1)

            if znachenie == 2:
                pygame.draw.circle(okno, mimo_cvet, (x + razmer_kletki // 2, y + razmer_kletki // 2), 5)
            elif znachenie in [3, 4]:
                pygame.draw.line(okno, belyy, (x + 7, y + 7), (x + razmer_kletki - 7, y + razmer_kletki - 7), 2)
                pygame.draw.line(okno, belyy, (x + razmer_kletki - 7, y + 7), (x + 7, y + razmer_kletki - 7), 2)


def narisovat_menyu(mx, my):
    zagolovok = shrift_bolshoy.render("МОРСКОЙ БОЙ", True, belyy)
    okno.blit(zagolovok, (shirina_okna // 2 - zagolovok.get_width() // 2, 110))

    podzag = shrift_malyy.render("Меню, правила, игра, очки и таблица рекордов", True, seryy)
    okno.blit(podzag, (shirina_okna // 2 - podzag.get_width() // 2, 165))

    narisovat_knopku(kn_igrat, "Начать игру", mx, my)
    narisovat_knopku(kn_pravila, "Правила игры", mx, my)
    narisovat_knopku(kn_rekordy, "Таблица рекордов", mx, my)
    narisovat_knopku(kn_vyhod, "Выход", mx, my, cvet=(140, 50, 60), cvet_navedeno=(175, 65, 75))


def narisovat_pravila(mx, my):
    zagolovok = shrift_sredniy.render("ПРАВИЛА ИГРЫ", True, belyy)
    okno.blit(zagolovok, (shirina_okna // 2 - zagolovok.get_width() // 2, 65))

    pygame.draw.rect(okno, ramka, (90, 115, 780, 440), border_radius=8)
    pygame.draw.rect(okno, belyy, (90, 115, 780, 440), 2, border_radius=8)

    stroki = [
        "1. Перед стартом введи имя (пустое имя нельзя).",
        "2. Поля 10 на 10. Корабли: 4, 3, 3, 2, 2, 2, 1, 1, 1, 1.",
        "3. Кликай по клеткам правого поля, чтобы выстрелить.",
        "4. Попал (+10 очков) — ходишь ещё раз. Потопил (+30 очков).",
        "5. За победу добавляется +100 очков.",
        "6. После игры результат сохраняется в таблицу рекордов.",
        "7. В таблице рекордов можно отфильтровать записи по имени.",
    ]

    y = 138
    for s in stroki:
        t = shrift_obychnyy.render(s, True, belyy)
        okno.blit(t, (115, y))
        y += 56

    narisovat_knopku(kn_nazad, "Назад в меню", mx, my)


def narisovat_vvod_imeni(imya_igroka, tekst_oshibki, mx, my):
    zagolovok = shrift_sredniy.render("ВВЕДИ ИМЯ ИГРОКА", True, belyy)
    okno.blit(zagolovok, (shirina_okna // 2 - zagolovok.get_width() // 2, 120))

    podskazka = shrift_malyy.render("Оно запишется в таблицу рекордов после боя", True, seryy)
    okno.blit(podskazka, (shirina_okna // 2 - podskazka.get_width() // 2, 160))

    pygame.draw.rect(okno, ramka, pole_vvoda_imeni, border_radius=6)
    if tekst_oshibki != "":
        pygame.draw.rect(okno, krasnyy, pole_vvoda_imeni, 2, border_radius=6)
    else:
        pygame.draw.rect(okno, belyy, pole_vvoda_imeni, 2, border_radius=6)

    if imya_igroka == "":
        t = shrift_obychnyy.render("Напиши имя...", True, seryy)
    else:
        t = shrift_obychnyy.render(imya_igroka, True, belyy)
    okno.blit(t, (pole_vvoda_imeni.x + 12, pole_vvoda_imeni.y + 13))

    if tekst_oshibki != "":
        err = shrift_malyy.render(tekst_oshibki, True, krasnyy)
        okno.blit(err, (shirina_okna // 2 - err.get_width() // 2, 295))

    narisovat_knopku(kn_prodolzhit, "Продолжить", mx, my, cvet=(45, 140, 80), cvet_navedeno=(60, 170, 95))
    narisovat_knopku(kn_v_menyu, "В меню", mx, my)


def narisovat_igru(imya_igroka, ochki, soobshchenie, konec_igry, pobeda,
                   pole_igroka, pole_vraga, mx, my):
    verh = shrift_sredniy.render("Игрок: " + imya_igroka + "   |   Очки: " + str(ochki), True, zelenyy)
    okno.blit(verh, (shirina_okna // 2 - verh.get_width() // 2, 28))

    st = shrift_obychnyy.render(soobshchenie, True, belyy)
    okno.blit(st, (shirina_okna // 2 - st.get_width() // 2, 72))

    nadp_lev = shrift_obychnyy.render("ТВОЁ ПОЛЕ", True, seryy)
    nadp_prav = shrift_obychnyy.render("ПОЛЕ ВРАГА", True, seryy)
    okno.blit(nadp_lev, (nachalo_x_igrok + (razmer_polya * razmer_kletki) // 2 - nadp_lev.get_width() // 2, nachalo_y_pole - 34))
    okno.blit(nadp_prav, (nachalo_x_vrag + (razmer_polya * razmer_kletki) // 2 - nadp_prav.get_width() // 2, nachalo_y_pole - 34))

    narisovat_pole(pole_igroka, nachalo_x_igrok, nachalo_y_pole, skryt_korabli=False)
    narisovat_pole(pole_vraga, nachalo_x_vrag, nachalo_y_pole, skryt_korabli=not konec_igry)

    if konec_igry:
        pygame.draw.rect(okno, ramka, (200, 115, 560, 62), border_radius=8)
        pygame.draw.rect(okno, belyy, (200, 115, 560, 62), 2, border_radius=8)
        if pobeda:
            itog_txt = "ПОБЕДА! Очки: " + str(ochki) + " (сохранено)"
            itog_col = zelenyy
        else:
            itog_txt = "ПОРАЖЕНИЕ! Очки: " + str(ochki) + " (сохранено)"
            itog_col = krasnyy
        itog_lbl = shrift_sredniy.render(itog_txt, True, itog_col)
        okno.blit(itog_lbl, (shirina_okna // 2 - itog_lbl.get_width() // 2, 132))

    if not konec_igry:
        narisovat_knopku(kn_pererasstavit, "Перерасставить", mx, my)
    narisovat_knopku(kn_igra_v_menyu, "В меню", mx, my)


def narisovat_rekordy(vse_rekordy, filtr_imya, mx, my):
    zagolovok = shrift_sredniy.render("ТАБЛИЦА РЕКОРДОВ", True, belyy)
    okno.blit(zagolovok, (shirina_okna // 2 - zagolovok.get_width() // 2, 45))

    podp = shrift_malyy.render("Фильтр по имени (просто печатай на клавиатуре, Backspace — стереть):", True, seryy)
    okno.blit(podp, (180, 105))

    pygame.draw.rect(okno, ramka, pole_filtra, border_radius=6)
    pygame.draw.rect(okno, belyy, pole_filtra, 2, border_radius=6)

    if filtr_imya == "":
        f_txt = shrift_obychnyy.render("Все игроки (введи имя для поиска)...", True, seryy)
    else:
        f_txt = shrift_obychnyy.render(filtr_imya, True, belyy)
    okno.blit(f_txt, (pole_filtra.x + 10, pole_filtra.y + 10))

    narisovat_knopku(kn_sbros_filtra, "Сбросить фильтр", mx, my)

    # Отбираем записи по фильтру
    pokazat = []
    for zap in vse_rekordy:
        if filtr_imya.strip().lower() in zap[0].lower():
            pokazat.append(zap)

    pygame.draw.rect(okno, ramka, (140, 195, 680, 380), border_radius=8)
    pygame.draw.rect(okno, belyy, (140, 195, 680, 380), 2, border_radius=8)

    if len(pokazat) == 0:
        pust = shrift_obychnyy.render("Записей пока нет.", True, seryy)
        okno.blit(pust, (shirina_okna // 2 - pust.get_width() // 2, 365))
    else:
        y = 212
        mesto = 1
        # Показываем до 10 лучших записей, чтобы влезли на экран
        for zap in pokazat[:10]:
            stroka_tablicy = str(mesto) + ". " + zap[0] + " — " + str(zap[1]) + " очков (" + zap[2] + ")"
            cvet_str = zelenyy if zap[2] == "Победа" else belyy
            lbl = shrift_obychnyy.render(stroka_tablicy, True, cvet_str)
            okno.blit(lbl, (165, y))
            y += 35
            mesto += 1

    narisovat_knopku(kn_nazad, "Назад в меню", mx, my)


def nachat_novyy_boy():
    p_pole, p_korabli = rasstavit_korabli()
    v_pole, v_korabli = rasstavit_korabli()
    return p_pole, p_korabli, v_pole, v_korabli, 0, "igrok", "Твой ход! Кликни по полю врага.", False, False, False


def main():
    chasy = pygame.time.Clock()
    ekran = "menu"
    imya_igroka = ""
    tekst_oshibki = ""
    filtr_imya = ""
    vse_rekordy = zagruzit_rekordy()

    pole_igroka, korabli_igroka, pole_vraga, korabli_vraga, ochki, hod_kto, soobshchenie, konec_igry, pobeda, rekord_sohranen = nachat_novyy_boy()

    rabotaet = True
    while rabotaet:
        mx, my = pygame.mouse.get_pos()

        for sobytie in pygame.event.get():
            if sobytie.type == pygame.QUIT:
                rabotaet = False

            if sobytie.type == pygame.KEYDOWN:
                if sobytie.key == pygame.K_ESCAPE:
                    if ekran == "menu":
                        rabotaet = False
                    else:
                        ekran = "menu"
                        tekst_oshibki = ""

                elif ekran == "name_input":
                    if sobytie.key == pygame.K_BACKSPACE:
                        imya_igroka = imya_igroka[:-1]
                        tekst_oshibki = ""
                    elif sobytie.key == pygame.K_RETURN:
                        if imya_igroka.strip() == "":
                            tekst_oshibki = "Ошибка: введи имя!"
                        else:
                            imya_igroka = imya_igroka.strip()
                            tekst_oshibki = ""
                            pole_igroka, korabli_igroka, pole_vraga, korabli_vraga, ochki, hod_kto, soobshchenie, konec_igry, pobeda, rekord_sohranen = nachat_novyy_boy()
                            ekran = "game"
                    else:
                        if len(imya_igroka) < 20 and sobytie.unicode.isprintable():
                            imya_igroka = imya_igroka + sobytie.unicode
                            tekst_oshibki = ""

                elif ekran == "records":
                    if sobytie.key == pygame.K_BACKSPACE:
                        filtr_imya = filtr_imya[:-1]
                    else:
                        if len(filtr_imya) < 20 and sobytie.unicode.isprintable():
                            filtr_imya = filtr_imya + sobytie.unicode

            if sobytie.type == pygame.MOUSEBUTTONDOWN and sobytie.button == 1:
                if ekran == "menu":
                    if kn_igrat.collidepoint(mx, my):
                        tekst_oshibki = ""
                        ekran = "name_input"
                    elif kn_pravila.collidepoint(mx, my):
                        ekran = "rules"
                    elif kn_rekordy.collidepoint(mx, my):
                        filtr_imya = ""
                        vse_rekordy = zagruzit_rekordy()
                        ekran = "records"
                    elif kn_vyhod.collidepoint(mx, my):
                        rabotaet = False

                elif ekran == "rules":
                    if kn_nazad.collidepoint(mx, my):
                        ekran = "menu"

                elif ekran == "name_input":
                    if kn_prodolzhit.collidepoint(mx, my):
                        if imya_igroka.strip() == "":
                            tekst_oshibki = "Ошибка: имя не может быть пустым!"
                        else:
                            imya_igroka = imya_igroka.strip()
                            tekst_oshibki = ""
                            pole_igroka, korabli_igroka, pole_vraga, korabli_vraga, ochki, hod_kto, soobshchenie, konec_igry, pobeda, rekord_sohranen = nachat_novyy_boy()
                            ekran = "game"
                    elif kn_v_menyu.collidepoint(mx, my):
                        tekst_oshibki = ""
                        ekran = "menu"

                elif ekran == "records":
                    if kn_sbros_filtra.collidepoint(mx, my):
                        filtr_imya = ""
                    elif kn_nazad.collidepoint(mx, my):
                        ekran = "menu"

                elif ekran == "game":
                    if kn_igra_v_menyu.collidepoint(mx, my):
                        ekran = "menu"
                    elif not konec_igry and kn_pererasstavit.collidepoint(mx, my):
                        pole_igroka, korabli_igroka, pole_vraga, korabli_vraga, ochki, hod_kto, soobshchenie, konec_igry, pobeda, rekord_sohranen = nachat_novyy_boy()
                        soobshchenie = "Корабли перерасставлены! Твой ход."

                    elif not konec_igry and hod_kto == "igrok":
                        shirina_polya = razmer_polya * razmer_kletki
                        vysota_polya = razmer_polya * razmer_kletki
                        if nachalo_x_vrag <= mx < nachalo_x_vrag + shirina_polya and nachalo_y_pole <= my < nachalo_y_pole + vysota_polya:
                            k = (mx - nachalo_x_vrag) // razmer_kletki
                            s = (my - nachalo_y_pole) // razmer_kletki

                            if pole_vraga[s][k] in [0, 1]:
                                if pole_vraga[s][k] == 1:
                                    pole_vraga[s][k] = 3
                                    ochki = ochki + 10
                                    potuplen = proverit_potuplen(pole_vraga, korabli_vraga, s, k)
                                    if potuplen:
                                        ochki = ochki + 30
                                        soobshchenie = "Потопил! +40 очков. Ходи ещё!"
                                    else:
                                        soobshchenie = "Попал! +10 очков. Ходи ещё!"
                                        
                                    if vse_korabli_potupleny(korabli_vraga, pole_vraga):
                                        ochki = ochki + 100
                                        konec_igry = True
                                        pobeda = True
                                        soobshchenie = "Победа!, все корабли врага потоплены (+100)."
                                else:
                                    pole_vraga[s][k] = 2
                                    soobschenie = "Мимо! Ходит соперник..."
                                    hod_kto = "bot"
        #Ход бота
        if ekran == "game" and not konec_igry and hod_kto == "bot":
            pygame.time.delay(250)
            rez_bota = hod_bota(pole_igroka, korabli_igroka)
            if rez_bota == "popal":
                soobshchenie = "Соперник попал! Ход бота продолжается..."
            elif rez_bota == "potuplen":
                soobshchenie = "Соперник потопил твой корабль! Ход бота продолжается..."
            else:
                soobshchenie = "Соперник промахнулся! Твой ход."
                hod_kto = "igrok"
            if vse_korabli_potupleny(korabli_igroka, pole_igroka):
                konec_igry = True
                pobeda = False
                soobshchenie = "Все твои корабли потоплены!"
        # Сохранияем рекорд один раз, когда игра закоечилась
        if ekran == "game" and konec_igry and not rekord_sohranen:
            sohranit_rekord(imya_igroka, ochki, pobeda)
            rekord_sohranen = True
            vse_rekordy = zagruzit_rekordy()

        okno.fill(fon)

        if ekran == "menu":
            narisovat_menyu(mx, my)
        elif ekran == "rules":
            narisovat_pravila(mx, my)
        elif ekran == "name_input":
            narisovat_vvod_imeni(imya_igroka, tekst_oshibki, mx, my)
        elif ekran == "game":
            narisovat_igru(imya_igroka, ochki, soobshchenie, konec_igry, pobeda, pole_igroka, pole_vraga, mx, my)
        elif ekran == "records":
            narisovat_rekordy(vse_rekordy, filtr_imya, mx, my)

        pygame.display.flip()
        chasy.tick(60)
    
    pygame.quit()

main()
                
