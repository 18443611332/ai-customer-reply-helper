import streamlit as st
from customer_reply import analyze_customer_message

st.set_page_config(
    page_title="AI 客服回复助手",
    page_icon="💬",
    layout="wide"
)

st.title("💬 AI 客服回复助手")
st.caption("输入客户问题和商家资料，AI 帮你生成专业回复。")

with st.sidebar:
    st.header("使用说明")
    st.write("1. 输入客户问题")
    st.write("2. 输入商家资料")
    st.write("3. 选择回复风格")
    st.write("4. 点击按钮生成结果")

    st.divider()

    reply_style = st.selectbox(
        "回复风格",
        ["专业友好", "热情促单", "简洁直接"]
    )

st.subheader("客户问题")
customer_message = st.text_area(
    "请粘贴客户发来的消息",
    height=180,
    placeholder="例如：这个课程多少钱？有没有优惠？现在报名什么时候可以开始学习？"
)

st.subheader("商家资料")
business_info = st.text_area(
    "请填写你的产品/服务说明、价格、发货或开课时间、售后规则等",
    height=220,
    placeholder="例如：我们是 Python 入门课程，原价299元，现在优惠价199元。报名后当天开通学习权限，支持7天内退款。"
)

if st.button("生成客服回复", type="primary"):
    if not customer_message.strip() or not business_info.strip():
        st.warning("请先填写客户问题和商家资料。")
    else:
        with st.spinner("AI 正在生成，请稍等..."):
            try:
                result = analyze_customer_message(
                    customer_message,
                    business_info,
                    reply_style
                )

                st.success("生成成功！")

                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("客户意图")
                    st.info(result["intent"])

                with col2:
                    st.subheader("紧急程度")
                    st.warning(result["urgency"])

                st.subheader("推荐回复")
                st.text_area(
                    "你可以直接复制这段发给客户",
                    value=result["reply"],
                    height=180
                )

                st.subheader("下一步建议")
                st.write(result["next_action"])

            except Exception as e:
                st.error(f"出错了：{e}")