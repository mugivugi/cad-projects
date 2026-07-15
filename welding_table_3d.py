import cadquery as cq

def build_straight_welding_table():
    # --- БАЗОВЫЕ ГАБАРИТЫ СТОЛА (в мм) ---
    L = 1600.0       # Длина стола
    W = 800.0        # Ширина стола
    H = 850.0        # Полная высота стола
    
    strip_w = 100.0  # Ширина полосы столешницы
    strip_t = 5.0    # Толщина полосы
    gap = 50.0       # Зазор между полосами
    num_strips = 11  # Поперечная раскладка полос
    
    pipe_f = 50.0    # Сечение труб рамы (50х50)
    pipe_l = 90.0    # Сечение массивных ножек (90х90)
    
    leg_h = H - strip_t - pipe_f  # Высота ножек = 795 мм
    brace_z = 150.0               # Высота нижней рамы от пола
    
    # Инициализируем сборку стола
    assembly = cq.Assembly(name="Straight_Welding_Table")

    # Палитра цветов для Autodesk Viewer
    color_strip = cq.Color(0.25, 0.25, 0.25) # Темный металл для верха
    color_frame = cq.Color(0.2, 0.5, 0.3)    # Зеленый для верхней рамы
    color_legs = cq.Color(0.4, 0.4, 0.4)     # Серый для ножек 90х90
    color_braces = cq.Color(0.2, 0.4, 0.6)   # Синий для новой нижней рамы из 5 труб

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
    # 4. НОВАЯ НИЖНЯЯ РАМА: ПРЯМЫЕ ТРУБЫ С ТОРЦЕВЫМ ПРИЛЕГАНИЕМ
    # =========================================================
    # Длина продольных труб рассчитана так, чтобы они жестко упирались 
    # в поперечные торцевые балки без зазоров: 1600 - 100 - 50 = 1450 мм
    bottom_long_len = L - (2 * leg_offset_x) - pipe_f 
    bottom_cross_len = W - (2 * leg_offset_y) - pipe_l # 620 мм (чисто между ножек)

    # 2 Поперечные торцевые трубы (Синие, жестко связывают ножки)
    brace_c1 = cq.Workplane("XY").box(pipe_f, bottom_cross_len, pipe_f).translate((leg_offset_x, W/2, brace_z + pipe_f/2))
    brace_c2 = cq.Workplane("XY").box(pipe_f, bottom_cross_len, pipe_f).translate((L - leg_offset_x, W/2, brace_z + pipe_f/2))
    assembly.add(brace_c1, name="Bottom_Cross_Left", color=color_braces)
    assembly.add(brace_c2, name="Bottom_Cross_Right", color=color_braces)

    # 3 Продольных трубы (Синие: Передняя, Центральная, Задняя)
    # Они идеально ложатся встык между левой и правой поперечинами
    y_positions_bottom = [leg_offset_y, W/2, W - leg_offset_y]
    names_bottom = ["Bottom_Long_Front", "Bottom_Long_Center", "Bottom_Long_Back"]
    
    for idx, y_pos in enumerate(y_positions_bottom):
        bottom_beam = cq.Workplane("XY").box(bottom_long_len, pipe_f, pipe_f).translate((L/2, y_pos, brace_z + pipe_f/2))
        assembly.add(bottom_beam, name=names_bottom[idx], color=color_braces)

    # --- СОХРАНЕНИЕ ---
    output_file = "straight_welding_table.stp"
    assembly.save(output_file, "STEP")
    print(f"🚀 Успех! Простая и надежная 3D-модель сгенерирована: {output_file}")

if __name__ == "__main__":
    build_straight_welding_table()
