import cadquery as cq

def build_straight_welding_table_v12():
    # --- БАЗОВЫЕ ГАБАРИТЫ СТОЛА (в мм) ---
    L = 1600.0       # Длина стола
    W = 800.0        # Ширина стола
    H = 850.0        # Полная высота стола
    
    strip_w = 100.0  # Ширина полосы столешницы
    strip_t = 4.0    # Толщина полосы (4 мм)
    gap = 50.0       # Зазор между полосами
    num_strips = 11  
    
    pipe_f = 50.0    # Сечение труб рамы (50х50)
    pipe_l = 90.0    # Сечение массивных ножек (90х90)
    
    leg_h = H - strip_t - pipe_f  # Высота ножек = 796 мм
    brace_z = 150.0               # Высота нижней рамы от пола
    
    # ИСПРАВЛЕННЫЙ РАСЧЕТ ВЫСОТЫ СТОЙКИ ЧИСТЫМИ:
    # Полная высота стола минус толщина столешницы(4), верхней рамы(50), 
    # высоты нижней рамы от пола(150) и толщины самой нижней рамы(50).
    # 850 - 4 - 50 - 150 - 50 = 596 мм чистой высоты для вставки!
    v_insert_h = H - strip_t - pipe_f - brace_z - pipe_f   # 596 мм
    
    # Инициализируем сборку стола
    assembly = cq.Assembly(name="Straight_Welding_Table_v12")

    # Палитра цветов для Autodesk Viewer
    color_strip = cq.Color(0.25, 0.25, 0.25) # Темный металл для верха
    color_frame = cq.Color(0.2, 0.5, 0.3)    # Зеленый для верхней рамы
    color_legs = cq.Color(0.4, 0.4, 0.4)     # Серый для ножек 90х90
    color_braces = cq.Color(0.2, 0.4, 0.6)   # Синий для нижней рамы
    color_inserts = cq.Color(0.9, 0.4, 0.1)  # Яркий оранжевый для вертикальных стоек-подпорок

    # =========================================================
    # 1. СТОЛЕШНИЦА (11 ПОЛОС ПОПЕРЕК СТОЛА)
    # =========================================================
    for i in range(num_strips):
        x_pos = i * (strip_w + gap) + (strip_w / 2)
        strip = cq.Workplane("XY").box(strip_w, W, strip_t).translate((x_pos, W/2, H - (strip_t/2)))
        assembly.add(strip, name=f"Strip_{i+1}", color=color_strip)

    # =========================================================
    # 2. УСИЛЕННАЯ ВЕРХНЯЯ РАМА (4 продольных + 3 поперечных)
    # =========================================================
    y_positions_top = [pipe_f/2, W/3, 2*W/3, W - pipe_f/2]
    for idx, y_pos in enumerate(y_positions_top):
        top_long = cq.Workplane("XY").box(L, pipe_f, pipe_f).translate((L/2, y_pos, H - strip_t - pipe_f/2))
        assembly.add(top_long, name=f"Top_Long_{idx+1}", color=color_frame)

    x_positions_top = [pipe_f/2, L/2, L - pipe_f/2]
    cross_len = W - (2 * pipe_f)
    for idx, x_pos in enumerate(x_positions_top):
        top_cross = cq.Workplane("XY").box(pipe_f, cross_len, pipe_f).translate((x_pos, W/2, H - strip_t - pipe_f/2))
        assembly.add(top_cross, name=f"Top_Cross_{idx+1}", color=color_frame)

    # =========================================================
    # 3. МАССИВНЫЕ НОЖКИ СТОЛА (90х90)
    # =========================================================
    leg_offset_x = pipe_l / 2 + 5
    leg_offset_y = pipe_l / 2 + 5
    leg_coords = [
        (leg_offset_x, leg_offset_y),
        (L - leg_offset_x, leg_offset_y),
        (L - leg_offset_x, W - leg_offset_y),
        (leg_offset_x, W - leg_offset_y)
    ]
    for idx, (lx, ly) in enumerate(leg_coords):
        leg = cq.Workplane("XY").box(pipe_l, pipe_l, leg_h).translate((lx, ly, leg_h / 2))
        assembly.add(leg, name=f"Leg_{idx+1}", color=color_legs)

    # =========================================================
    # 4. НИЖНЯЯ РАМА ИЗ 5 ПРЯМЫХ ТРУБ
    # =========================================================
    bottom_long_len = L - (2 * leg_offset_x) - pipe_f 
    bottom_cross_len = W - (2 * leg_offset_y) - pipe_l 

    # 2 Поперечные торцевые трубы (связывают ножки)
    brace_c1 = cq.Workplane("XY").box(pipe_f, bottom_cross_len, pipe_f).translate((leg_offset_x, W/2, brace_z + pipe_f/2))
    brace_c2 = cq.Workplane("XY").box(pipe_f, bottom_cross_len, pipe_f).translate((L - leg_offset_x, W/2, brace_z + pipe_f/2))
    assembly.add(brace_c1, name="Bottom_Cross_Left", color=color_braces)
    assembly.add(brace_c2, name="Bottom_Cross_Right", color=color_braces)

    # 3 Продольных трубы (Передняя, Центральная, Задняя)
    y_positions_bottom = [leg_offset_y, W/2, W - leg_offset_y]
    names_bottom = ["Bottom_Long_Front", "Bottom_Long_Center", "Bottom_Long_Back"]
    for idx, y_pos in enumerate(y_positions_bottom):
        bottom_beam = cq.Workplane("XY").box(bottom_long_len, pipe_f, pipe_f).translate((L/2, y_pos, brace_z + pipe_f/2))
        assembly.add(bottom_beam, name=names_bottom[idx], color=color_braces)

    # =========================================================
    # 5. ИСПРАВЛЕННЫЕ ВЕРТИКАЛЬНЫЕ СТОЙКИ-ПОДПОРКИ (ТОЧНЫЙ ЦЕНТР Z)
    # =========================================================
    # Точная координата центра бруска по оси Z, чтобы он сел ровно между рамами
    z_center_pos = brace_z + pipe_f + (v_insert_h / 2)
    
    # Стойка 1: По центру стола (X = 800) между центральными продольными балками
    insert_center = (
        cq.Workplane("XY")
        .box(pipe_f, pipe_f, v_insert_h)
        .translate((L/2, W/2, z_center_pos))
    )
    # Стойка 2: По центру стола (X = 800) между боковыми передними продольными балками
    insert_front = (
        cq.Workplane("XY")
        .box(pipe_f, pipe_f, v_insert_h)
        .translate((L/2, leg_offset_y, z_center_pos))
    )
    
    assembly.add(insert_center, name="Vertical_Center_Support", color=color_inserts)
    assembly.add(insert_front, name="Vertical_Front_Support", color=color_inserts)

    # --- СОХРАНЕНИЕ ---
    output_file = "straight_welding_table_v12.stp"
    assembly.save(output_file, "STEP")
    print(f"🚀 Успех! Вертикальные стойки выровнены по высоте: {output_file}")

if __name__ == "__main__":
    build_straight_welding_table_v12()
