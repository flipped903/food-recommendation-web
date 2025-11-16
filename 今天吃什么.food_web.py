import streamlit as st
import random
import os
import json
from PIL import Image
import urllib.request
import io
from datetime import datetime, timedelta
from collections import Counter

# 配置
CACHE_DIR = "food_image_cache"
HISTORY_FILE = "food_selection_history.json"
os.makedirs(CACHE_DIR, exist_ok=True)

# 34种菜品数据
FOODS = [
    ("牛肉面", "https://img.freepik.com/free-photo/tasty-beef-noodles-with-chili-oil_2829-19831.jpg?w=826"),
    ("黄焖鸡", "https://img.freepik.com/free-photo/delicious-chicken-rice-bowl-with-vegetables_2829-19827.jpg?w=826"),
    ("麻辣香锅", "https://img.freepik.com/free-photo/spicy-chicken-noodles-in-bowl_2829-19825.jpg?w=826"),
    ("螺蛳粉", "https://img.freepik.com/free-photo/delicious-spicy-noodles-with-sausage_2829-19823.jpg?w=826"),
    ("麻辣烫", "https://img.freepik.com/free-photo/hot-pot-ingredients-assorted-vegetables-meat_2829-19819.jpg?w=826"),
    ("盖浇饭", "https://img.freepik.com/free-photo/chicken-rice-bowl-with-vegetables_2829-19817.jpg?w=826"),
    ("汉堡", "https://img.freepik.com/free-photo/tasty-burger-with-fries_2829-19815.jpg?w=826"),
    ("寿司", "https://img.freepik.com/free-photo/sushi-rolls-platter_2829-19813.jpg?w=826"),
    ("饺子", "https://img.freepik.com/free-photo/dumplings-with-sauce_2829-19811.jpg?w=826"),
    ("馄饨", "https://img.freepik.com/free-photo/delicious-dumpling-soup_2829-19809.jpg?w=826"),
    ("米线", "https://img.freepik.com/free-photo/tasty-rice-noodles-with-meat_2829-19807.jpg?w=826"),
    ("披萨", "https://img.freepik.com/free-photo/delicious-pepperoni-pizza_2829-19805.jpg?w=826"),
    ("炸鸡", "https://img.freepik.com/free-photo/crispy-fried-chicken-with-fries_2829-19803.jpg?w=826"),
    ("减脂餐", "https://img.freepik.com/free-photo/healthy-salad-bowl-with-chicken_2829-19801.jpg?w=826"),
    ("鸡公煲", "https://img.freepik.com/free-photo/spicy-chicken-stew_2829-19797.jpg?w=826"),
    ("铁锅焖面", "https://img.freepik.com/free-photo/delicious-noodle-dish-with-vegetables_2829-19795.jpg?w=826"),
    ("重庆小面", "https://img.freepik.com/free-photo/spicy-chinese-noodles_2829-19793.jpg?w=826"),
    ("火锅", "https://img.freepik.com/free-photo/hot-pot-with-assorted-ingredients_2829-19791.jpg?w=826"),
    ("炒面片", "https://img.freepik.com/free-photo/tasty-fried-noodles-with-vegetables_2829-19789.jpg?w=826"),
    ("炒拉条", "https://img.freepik.com/free-photo/delicious-fried-noodle-dish_2829-19787.jpg?w=826"),
    ("大盘鸡", "https://img.freepik.com/free-photo/spicy-chicken-dish-with-potatoes_2829-19785.jpg?w=826"),
    ("猪蹄煲", "https://img.freepik.com/free-photo/tasty-pork-trotter-stew_2829-19783.jpg?w=826"),
    ("烤肉拌饭", "https://img.freepik.com/free-photo/grilled-meat-rice-bowl_2829-19781.jpg?w=826"),
    ("炸酱面", "https://img.freepik.com/free-photo/noodles-with-savory-sauce_2829-19779.jpg?w=826"),
    ("自选米饭", "https://img.freepik.com/free-photo/assorted-rice-bowl-with-vegetables_2829-19777.jpg?w=826"),
    ("武汉热干面", "https://img.freepik.com/free-photo/chinese-noodles-with-sesame-sauce_2829-19775.jpg?w=826"),
    ("烤串", "https://img.freepik.com/free-photo/grilled-meat-skewers_2829-19773.jpg?w=826"),
    ("肉蛋堡", "https://img.freepik.com/free-photo/delicious-burger-with-egg_2829-19771.jpg?w=826"),
    ("麻酱火鸡面", "https://img.freepik.com/free-photo/spicy-noodles-with-sesame-sauce_2829-19769.jpg?w=826"),
    ("梅菜扣肉饼", "https://img.freepik.com/free-photo/meat-patty-with-vegetables_2829-19767.jpg?w=826"),
    ("香葱大饼", "https://img.freepik.com/free-photo/delicious-flatbread-with-scallions_2829-19765.jpg?w=826"),
    ("煎饼果子", "https://img.freepik.com/free-photo/chinese-pancake-with-egg_2829-19763.jpg?w=826"),
    ("饭团", "https://img.freepik.com/free-photo/rice-ball-with-seaweed_2829-19761.jpg?w=826")
]

# 加载图片（带本地缓存）
def load_image(food_name, url, size=(100, 100)):
    cache_file = os.path.join(CACHE_DIR, f"{food_name}.jpg")
    try:
        # 优先用缓存
        if os.path.exists(cache_file):
            img = Image.open(cache_file)
        else:
            # 下载图片
            with urllib.request.urlopen(url, timeout=5) as response:
                img = Image.open(io.BytesIO(response.read()))
            img.save(cache_file)  # 保存到缓存
        img.thumbnail(size)
        return img
    except:
        # 加载失败用默认图
        return Image.new("RGB", size, "lightgray")

# 加载/保存历史选择
def load_history():
    return json.load(open(HISTORY_FILE, "r", encoding="utf-8")) if os.path.exists(HISTORY_FILE) else []
def save_history(foods):
    history = load_history()
    history.extend(foods)
    json.dump(history[-20:], open(HISTORY_FILE, "w", encoding="utf-8"))  # 保留最近20条


# 网页主逻辑
def main():
    st.title("今日美食推荐")
    
    # 初始化会话状态（保存选中的菜品）
    if "selected" not in st.session_state:
        st.session_state.selected = set()
    if "history" not in st.session_state:
        st.session_state.history = load_history()

    # 1. 今日推荐弹窗（首次加载显示）
    if "popup_shown" not in st.session_state:
        st.session_state.popup_shown = True
        with st.expander("今日热门推荐", expanded=True):
            cols = st.columns(3)
            top_foods = random.sample(FOODS, 3)
            for i, (name, url) in enumerate(top_foods):
                with cols[i]:
                    st.image(load_image(name, url, (80,80)), caption=name)
                    if st.button(f"选{name}", key=f"popup_{name}"):
                        st.session_state.selected.add(name)

    # 2. 历史选择查看（侧边栏）
    with st.sidebar:
        st.subheader("历史偏好")
        if st.session_state.history:
            unique_history = list(reversed(list(dict.fromkeys(reversed(st.session_state.history)))))[:5]
            for food in unique_history:
                if st.button(food, key=f"hist_{food}"):
                    st.session_state.selected.add(food)
        else:
            st.write("暂无历史选择")

    # 3. 菜品网格
    st.subheader("全部菜品")
    cols = st.columns(3)
    for i, (name, url) in enumerate(FOODS):
        with cols[i%3]:
            st.image(load_image(name, url), caption=name)
            # 选中/取消按钮
            if name in st.session_state.selected:
                if st.button(f"取消选择 {name}", key=f"unsel_{name}"):
                    st.session_state.selected.remove(name)
            else:
                if st.button(f"选择 {name}", key=f"sel_{name}"):
                    st.session_state.selected.add(name)

    # 4. 操作按钮
    col1, col2 = st.columns(2)
    with col1:
        if st.button("随机选2个"):
            st.session_state.selected.clear()
            st.session_state.selected.update([n for n, _ in random.sample(FOODS, 2)])
    with col2:
        if st.button("确认选择"):
            if not st.session_state.selected:
                st.warning("请至少选一个~")
            else:
                save_history(list(st.session_state.selected))
                st.session_state.history = load_history()
                st.success(f"已选：{', '.join(st.session_state.selected)}")

    # 5. 猜你喜欢（基于历史）
    if st.session_state.history:
        st.subheader("猜你喜欢")
        food_count = Counter(st.session_state.history)
        top_history = [f for f, _ in food_count.most_common(2)]
        recommend = top_history + [random.choice(FOODS)[0]]
        cols = st.columns(len(recommend))
        for i, name in enumerate(recommend):
            with cols[i]:
                url = next(u for n, u in FOODS if n == name)
                st.image(load_image(name, url, (80,80)), caption=name)
                if st.button(f"选{name}", key=f"like_{name}"):
                    st.session_state.selected.add(name)


if __name__ == "__main__":
    main()