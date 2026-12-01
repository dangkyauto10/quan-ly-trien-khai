"""Public, read-only handbook for TDV PREVIEW field participants.

This page uses no Google Sheets/Drive, login, or backend writes.
Every exercise is an illustrative, local Streamlit interaction only.
"""
GUIDE_URL = "https://quan-ly-trien-khai-qfzumkrq7escxbxpv9v9tr.streamlit.app/?guide=1"

TOPICS = (
    "📝 Đăng ký tham gia",
    "🔐 Đăng nhập & icon điện thoại",
    "🚚 Đội VC – báo giao hàng",
    "🔧 Đội KTV – báo lắp đặt",
    "📦 VC + LĐ và hàng tập kết",
    "📊 Lãnh đạo / ADMIN",
    "🧪 Thực hành thử (không lưu dữ liệu)",
)

READY_EXAMPLES = {
    "Chưa có hàng VC giao": False,
    "VC đã giao một phần": False,
    "VC đã giao đủ từng SKU tận xã": True,
    "KTV đã ký nhận đủ từng SKU tại điểm tập kết": True,
    "Thiếu biên bản hoặc chưa xác minh số lượng": False,
}


def can_demo_install(receipt, photo, gps):
    return bool(READY_EXAMPLES.get(receipt, False) and photo and gps)




PRIVACY_URL = "https://quan-ly-trien-khai-qfzumkrq7escxbxpv9v9tr.streamlit.app/?privacy=1"


def render_privacy_policy():
    """Public privacy notice for Google OAuth branding and project users."""
    import streamlit as st

    st.markdown(
        "<div style='max-width:900px;margin:auto;line-height:1.65'>"
        "<h1>Chính sách bảo mật — Quản lý dự án TDV</h1>"
        "<p><strong>Cập nhật:</strong> 11/11/2026</p>"
        "<p>Ứng dụng hỗ trợ quản lý phân bổ, vận chuyển, lắp đặt và đối soát "
        "trong các dự án. Liên hệ về quyền riêng tư: "
        "<a href='mailto:dangkyauto10@gmail.com'>dangkyauto10@gmail.com</a>.</p>"
        "<h2>Dữ liệu ứng dụng xử lý</h2>"
        "<p>Ứng dụng xử lý thông tin tài khoản/đội, điểm được phân công, "
        "nhiệm vụ, báo cáo, ảnh hiện trường và tọa độ GPS khi quy trình "
        "lắp đặt yêu cầu check-in. Đội vận chuyển không bắt buộc GPS.</p>"
        "<h2>Google Drive</h2>"
        "<p>Khi quản trị viên kết nối Drive, ứng dụng dùng quyền "
        "<code>drive.file</code> và Google Picker để xác nhận thư mục ảnh "
        "dự án. Ứng dụng lưu ảnh báo cáo do người dùng gửi vào thư mục đó; "
        "không dùng quyền này để quét toàn bộ Drive hoặc quảng cáo.</p>"
        "<h2>Mục đích, nơi lưu và chia sẻ</h2>"
        "<p>Dữ liệu chỉ phục vụ điều hành, kiểm tra và đối soát dự án. "
        "Báo cáo được lưu trong Google Sheet của dự án; ảnh được lưu trong "
        "thư mục Google Drive do quản trị viên cấu hình. Quyền truy cập "
        "được giới hạn theo vai trò trong ứng dụng và quyền chia sẻ của "
        "tài khoản Google. Dữ liệu không được bán.</p>"
        "<h2>Lưu giữ và yêu cầu hỗ trợ</h2>"
        "<p>Dữ liệu được giữ trong Sheet/Drive của dự án cho đến khi quản trị "
        "viên xử lý theo hồ sơ dự án. Để yêu cầu xem, sửa hoặc xóa dữ liệu, "
        "liên hệ quản trị viên dự án qua email ở trên.</p>"
        "<p>Việc kết nối Google Drive có thể được thu hồi trong cài đặt "
        "Tài khoản Google. Sau khi thu hồi, ứng dụng không thể tải ảnh lên "
        "Drive cho đến khi quản trị viên kết nối lại.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    if st.button("← Về ứng dụng", key="privacy_back_home"):
        st.query_params.clear()
        st.rerun()


def render_guide():
    """Show phone-friendly guide within the same Streamlit app at ?guide=1."""
    import streamlit as st

    st.markdown(
        "<style>"
        ".tdv-guide-title {color:#173A73;font-weight:800;font-size:1.43rem;"
        "line-height:1.4;margin:0.3rem 0}"
        ".tdv-guide-intro {background:#F2F7FC;border:1px solid #DDE9F4;"
        "padding:13px;border-radius:14px;line-height:1.6}"
        "</style>",
        unsafe_allow_html=True
    )
    back, share = st.columns([1, 1])
    with back:
        if st.button("← Về app", key="guide_back_home", use_container_width=True):
            st.query_params.clear()
            st.rerun()
    with share:
        st.link_button("🔗 Mở link hướng dẫn", GUIDE_URL,
                       use_container_width=True)
    st.markdown('<div class="tdv-guide-title">📖 HƯỚNG DẪN SỬ DỤNG</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="tdv-guide-intro">Dành cho người đăng ký đội trưởng, '
        'đội vận chuyển (VC), kỹ thuật lắp đặt (KTV) và người được cấp quyền '
        'xem báo cáo. Chọn nội dung cần làm để đọc từng bước. '
        '<strong>Trang hướng dẫn và thực hành không lưu dữ liệu.</strong></div>',
        unsafe_allow_html=True)
    st.caption("QUẢN LÝ DỰ ÁN • Hướng dẫn cập nhật 01/12/2026. "
               "Có thể gửi riêng link hướng dẫn cho người mới qua Zalo.")
    st.markdown("[🔒 Chính sách bảo mật](" + PRIVACY_URL + ")")

    topic = st.selectbox("📌 Tôi muốn xem hướng dẫn", TOPICS,
                         key="guide_topic_choice")
    if topic == TOPICS[0]:
        st.markdown("#### 1. Đăng ký tham gia dự án")
        st.info("Hiện biểu mẫu công khai dùng để đăng ký **đội trưởng**. "
                "Thành viên trong đội do đội trưởng quản lý; gửi đăng ký "
                "không tạo tài khoản báo cáo ngay.")
        with st.expander("Bước 1 • Mở đăng ký", expanded=True):
            st.write("Mở trang app, chọn **📝 Đăng ký tham gia** tại "
                     "**CHỌN CHỨC NĂNG**. Chọn đúng **Dự án đăng ký**.")
        with st.expander("Bước 2 • Điền hồ sơ", expanded=True):
            st.write("Điền **Họ và tên**, **Điện thoại liên hệ (Zalo)**; "
                     "chọn các xã/đơn vị thuộc **khu vực đã hợp đồng**, "
                     "hoặc ghi địa bàn bổ sung; chọn **Chuyên môn / Nhiệm vụ** "
                     "và **Phương tiện**. Tiếp đó nhập **mật khẩu tự chọn** "
                     "(từ 6 ký tự có chữ và số, không bắt buộc chữ hoa hay "
                     "ký tự đặc biệt; nên từ 8 ký tự) và **nhập lại để xác nhận**. "
                     "Không dùng mật khẩu Zalo, ngày sinh hoặc số điện thoại.")
        with st.expander("Bước 3 • Gửi và chờ duyệt", expanded=True):
            st.write("Bấm **GỬI ĐĂNG KÝ** một lần; chờ thông báo "
                     "**đã nhận hồ sơ**. ADMIN kiểm tra và duyệt, "
                     "khi duyệt sẽ **tự kích hoạt mật khẩu vừa đăng ký**. "
                     "ADMIN xác nhận địa bàn khi duyệt. "
                     "Trước khi được duyệt vẫn chưa đăng nhập báo cáo được.")
        st.warning("Không gửi lại nhiều lần nếu chưa chắc hồ sơ đã lưu. "
                   "Hỏi ADMIN khi hồ sơ trùng hoặc chờ lâu.")

    elif topic == TOPICS[1]:
        st.markdown("#### 2. Đăng nhập và lưu biểu tượng app")
        with st.expander("Đăng nhập bằng HỌ TÊN", expanded=True):
            st.write("Sau khi ADMIN duyệt, bấm "
                     "**👷 ĐỘI TRƯỞNG – BÁO CÁO** → chọn **dự án**, tìm "
                     "và chọn **họ tên đã đăng ký**, nhập **mật khẩu riêng** → bấm **VÀO BÁO CÁO**. "
                     "Mã đội nội bộ không cần nhớ. Nếu trước đây đã "
                     "đăng ký mà chưa có mật khẩu, nhờ ADMIN cấp hoặc "
                     "đổi thành mật khẩu mình mong muốn.")
            st.caption("Nếu trùng họ tên hoặc chưa được cấp tài khoản, "
                       "hãy nhờ ADMIN xử lý; không thử tài khoản người khác.")
        with st.expander("Ghi nhớ đăng nhập 30 ngày"):
            st.write("Có thể tích **Ghi nhớ đăng nhập trên thiết bị này "
                     "(30 ngày)** nếu chức năng được ADMIN cấu hình. "
                     "Chỉ dùng trên điện thoại cá nhân; khi chọn ĐĂNG XUẤT "
                     "sẽ xóa phiên ghi nhớ.")
        st.info("📲 **Chỉ cần thêm biểu tượng một lần**. Nếu nhận link qua "
                "Zalo, mở bằng Safari (iPhone) hoặc Chrome (Android) trước.")
        iphone, android = st.tabs(["🍎 iPhone", "🤖 Android"])
        with iphone:
            st.write("**Safari → Chia sẻ (⬆️) → Thêm vào Màn hình chính "
                     "→ Thêm.** Nếu có công tắc Mở dưới dạng ứng dụng web "
                     "thì bật. Sau đó chạm icon TV để mở app.")
        with android:
            st.write("**Chrome → ⋮ → Cài đặt và tạo lối tắt** "
                     "(hoặc Thêm vào màn hình chính) **→ Thêm**. "
                     "Sau đó chạm icon TV để mở app.")
        st.caption("Biểu tượng trên màn hình chính là lối tắt/web app; "
                   "việc thêm cần chính người dùng xác nhận.")

    elif topic == TOPICS[2]:
        st.markdown("#### 3. Đội VC – giao hàng và báo cáo")
        with st.expander("Trước khi đi", expanded=True):
            st.write("Đăng nhập đội trưởng → chọn **📋 Báo cáo nhiệm vụ** "
                     "→ mở **📝 2. BÁO CÁO GIAO HÀNG / LẮP ĐẶT** "
                     "→ chọn **Điểm được giao để báo cáo**. "
                     "Chỉ báo các điểm được ADMIN phân công. Tại đầu màn hình "
                     "dùng **TÌM ĐƯỜNG ĐẾN ĐỊA ĐIỂM TIẾP THEO**: cho phép GPS, "
                     "gõ tên xã (có dấu hoặc không), chọn gợi ý rồi bấm "
                     "**CHỈ ĐƯỜNG GOOGLE MAPS**. Kiểm tra địa chỉ thật nếu chưa có tọa độ đích.")
        with st.expander("Tại điểm giao", expanded=True):
            st.write("Đối chiếu **SKU và số lượng** trên app với hàng giao thực. "
                     "Nếu giao đúng đủ theo các nhiệm vụ của điểm, "
                     "chọn **Đã giao hàng**, chụp 1–5 ảnh làm chứng cứ. "
                     "Báo cáo VC hiện không bắt buộc GPS.")
        with st.expander("Gửi báo cáo", expanded=True):
            st.write("Bấm **✅ GỬI BÁO CÁO** một lần rồi kiểm tra thông báo "
                     "lưu thành công. Không bấm gửi liên tục nếu báo lỗi "
                     "đồng bộ; báo ADMIN đối soát.")
        st.warning("Phiên bản này chưa có mẫu báo cáo giao thiếu theo "
                   "số lượng thực nhận từng SKU. Nếu **giao thiếu, giao sai "
                   "hoặc hàng hỏng**, KHÔNG chọn 'Đã giao hàng' đủ; "
                   "báo ADMIN đối soát trước.")

    elif topic == TOPICS[3]:
        st.markdown("#### 4. Đội KTV – kiểm tra hàng và lắp đặt")
        with st.expander("Bước 1 • Xem điểm sẵn sàng lắp", expanded=True):
            st.write("Đăng nhập đội trưởng → **📋 Báo cáo nhiệm vụ** "
                     "→ bấm mở **📦 1. KIỂM TRA HÀNG VC / TẬP KẾT**. "
                     "Tìm xã, chọn **Sẵn sàng lắp** hoặc "
                     "**Sẵn sàng lắp (tập kết)**, xem **SKU**, "
                     "số VC giao tận xã và số KTV ký nhận tại tập kết.")
        with st.expander("Bước 2 • Đi lắp từng xã", expanded=True):
            st.write("Đọc địa điểm được giao, bấm **Xem địa điểm trên Google "
                     "Maps** nếu cần. Nếu chưa xác minh GPS điểm đến, "
                     "kiểm tra kỹ địa chỉ thật trước khi di chuyển. "
                     "Chỉ lắp tại xã được phân công.")
        with st.expander("Bước 3 • Báo đã lắp xong", expanded=True):
            st.write("Mở **📝 2. BÁO CÁO GIAO HÀNG / LẮP ĐẶT** "
                     "→ chọn điểm → **Đã lắp đặt**. Khi hàng thực tế đủ "
                     "và lắp xong, tải **1–5 ảnh hiện trường**, "
                     "cho phép **check-in GPS** trên điện thoại "
                     "rồi bấm **✅ GỬI BÁO CÁO**.")
        st.warning("Không báo 'Đã lắp đặt' khi chưa có đủ hàng "
                   "đã giao tại xã hoặc chứng từ KTV nhận đủ ở điểm "
                   "tập kết. Báo cáo KTV phải có **ảnh và GPS**.")

    elif topic == TOPICS[4]:
        st.markdown("#### 5. Vận chuyển kết hợp lắp đặt / nhận tại tập kết")
        with st.expander("Đội vừa VC vừa lắp đặt", expanded=True):
            st.write("Với đội **VC + LĐ**, nếu đã giao đủ và lắp xong tại "
                     "điểm chưa báo cáo, chọn **Đã giao hàng và lắp đặt xong** "
                     "khi tùy chọn xuất hiện. Đối chiếu đủ SKU, chụp 1–5 ảnh "
                     "minh chứng cả hai công việc, check-in GPS, tích xác nhận "
                     "và bấm **GỬI BÁO CÁO** một lần. Hệ thống lưu hai báo cáo riêng. "
                     "Nếu mới giao hàng, chọn **Đã giao hàng**; khi lắp xong "
                     "chọn **Đã lắp đặt**. Nếu đã báo giao hoặc nhận tại tập kết, "
                     "tiếp tục luồng báo riêng, không gửi lại giao hàng.")
        with st.expander("VC giao gộp cho KTV tại một điểm", expanded=True):
            st.write("Ví dụ một đội KTV nhận nhiều xã vùng Đồng Văn – Yên "
                     "Minh – Quản Bạ tại **một điểm tập kết**: VC và KTV "
                     "**kiểm đếm, ký biên bản giấy**. ADMIN vào "
                     "**📦 Bàn giao tập kết** để ghi từng xã/từng SKU "
                     "theo biên bản và ảnh chữ ký. Chọn dự án, đội KTV nhận, "
                     "đội VC giao và các điểm; đối chiếu số lượng, nhập điểm tập kết, "
                     "địa chỉ, người giao và số biên bản giấy, tải ảnh biên bản ký, "
                     "tích xác nhận rồi bấm **GHI NHẬN BÀN GIAO TẬP KẾT**. "
                     "Nếu đã ghi nhận đủ SKU, không ghi lại biên bản.")
        with st.expander("KTV nhận rồi lắp theo địa bàn", expanded=True):
            st.write("KTV xem các xã có trạng thái **Sẵn sàng lắp (tập kết)**. "
                     "Mỗi xã được báo lắp xong **riêng**, kèm ảnh và GPS. "
                     "Bàn giao tập kết được theo dõi riêng, **không có "
                     "nghĩa VC đã giao tận từng xã**.")
        st.warning("Nếu số thực nhận thiếu so với biên bản, mất chứng từ "
                   "hoặc giao trùng, liên hệ ADMIN để đối soát; "
                   "không xác nhận đủ trên app.")

    elif topic == TOPICS[5]:
        st.markdown("#### 6. Lãnh đạo và ADMIN")
        with st.expander("Lãnh đạo xem tiến độ", expanded=True):
            st.write("Bấm **📊 LÃNH ĐẠO – XEM BÁO CÁO** → nhập **mật khẩu "
                     "Lãnh đạo** → **XEM BÁO CÁO**. "
                     "Lãnh đạo chỉ **xem**, không sửa được dự án.")
        with st.expander("Báo cáo phân biệt ba việc", expanded=True):
            st.write("**VC giao tận xã**, **KTV nhận hàng tại điểm tập kết**, "
                     "và **địa điểm đã lắp xong** là ba chỉ tiêu khác nhau. "
                     "Bấm **CẬP NHẬT** khi cần số liệu mới. Với ADMIN, "
                     "chọn dự án và bấm một trong sáu ô KPI để mở danh sách "
                     "điểm tương ứng. Năm vòng tròn thể hiện tỷ lệ trên tổng điểm; "
                     "không cộng các chỉ số vì có thể trùng điểm. Tìm theo tên xã, "
                     "mã điểm hoặc đội; mở **Xem số lượng từng SKU tại một điểm** "
                     "để đối chiếu. **Bảng tương tác** hỗ trợ sắp xếp và sao chép.")
        with st.expander("ADMIN xét duyệt và cấp quyền", expanded=True):
            st.write("ADMIN đăng nhập bằng **admin** và mật khẩu hiện tại → "
                     "mở **👥 Đăng ký & quản lý đội** "
                     "→ kiểm tra hồ sơ → **Đã duyệt**. Với hồ sơ mới "
                     "do đội trưởng tự đăng ký, **mật khẩu họ đã chọn được "
                     "kích hoạt tự động**; ADMIN không phải cấp lại. "
                     "ADMIN xác nhận địa bàn đúng hợp đồng khi duyệt; "
                     "các nhiệm vụ SKU được liên kết theo quyền đã duyệt. "
                     "Có thể giao bổ sung điểm chưa có đội hoặc thu hồi/giao lại "
                     "điểm chưa thực hiện qua các mục tương ứng. Với hồ sơ cũ hoặc do "
                     "ADMIN đăng ký hộ chưa có mật khẩu, dùng mục "
                     "**🔐 CẤP / ĐẶT LẠI MẬT KHẨU ĐỘI TRƯỞNG**, "
                     "nhập mật khẩu mới theo đề nghị của đội trưởng, nhập lại "
                     "để xác nhận, kiểm tra đúng người rồi bấm cấp/đặt lại. "
                     "Không tự tạo mật khẩu. Mật khẩu cũ chỉ lưu mã băm nên "
                     "không xem lại được; khi đặt lại, mật khẩu cũ mất hiệu lực. "
                     "Chỉ ADMIN và LÃNH ĐẠO được xem báo cáo tổng hợp.")
        st.info("Đội trưởng không xem báo cáo tiến độ tổng hợp của các đội khác.")

    else:
        st.markdown("#### 🧪 Thực hành thử – KHÔNG ghi Google Sheets")
        st.caption("Các tên, điểm và số lượng bên dưới chỉ là ví dụ. "
                   "Bấm thử thoải mái: không gửi hồ sơ, không tải ảnh "
                   "và không đổi trạng thái nhiệm vụ thật.")
        mode=st.selectbox("Chọn bài thử",[
            "Đăng ký hồ sơ minh họa",
            "Đội VC – kiểm tra trước khi báo giao",
            "Đội KTV – kiểm tra điều kiện báo lắp"],key="guide_demo_mode")
        if mode=="Đăng ký hồ sơ minh họa":
            st.text_input("Họ tên minh họa",value="Nguyễn Văn A (ví dụ)",
                          key="guide_demo_name")
            st.selectbox("Chuyên môn (thử)",[
                "Vận chuyển / Giao nhận","KTV lắp đặt",
                "Vận chuyển & Lắp đặt"],key="guide_demo_specialty")
            st.selectbox("Địa bàn (thử)",[
                "Đồng Văn","Yên Minh","Quản Bạ"],key="guide_demo_region")
            if st.button("🧪 GIẢ LẬP GỬI ĐĂNG KÝ",key="guide_demo_register"):
                st.success("Đây là kết quả MÔ PHỎNG. "
                           "Không có hồ sơ nào được gửi. Khi đăng ký thật, "
                           "quay lại app và chọn 'Đăng ký tham gia'.")
        elif mode=="Đội VC – kiểm tra trước khi báo giao":
            location=st.selectbox("Điểm giả lập",[
                "Xã A (ví dụ)","Xã B (ví dụ)"],key="guide_demo_vc_site")
            enough=st.checkbox("Đã kiểm đếm giao đủ tất cả SKU",
                               key="guide_demo_vc_enough")
            photo=st.checkbox("Đã chụp ảnh giao hàng",
                              key="guide_demo_vc_photo")
            if st.button("🧪 KIỂM TRA GIẢ LẬP",key="guide_demo_vc"):
                if enough and photo:
                    st.success("Ví dụ hợp lệ: đủ hàng và có ảnh. "
                               "Trong app thật phải chọn nhiệm vụ "
                               "được giao rồi bấm GỬI BÁO CÁO.")
                else:
                    st.warning("Chưa đủ điều kiện báo giao xong. "
                               "Không đánh dấu Đã giao hàng nếu chưa đủ "
                               "hàng thực tế hoặc thiếu ảnh.")
        else:
            scenario=st.selectbox("Tình trạng hàng (thử)",list(READY_EXAMPLES),
                                  key="guide_demo_stock")
            photo=st.checkbox("Đã có ảnh lắp đặt",key="guide_demo_ld_photo")
            gps=st.checkbox("Đã check-in GPS",key="guide_demo_ld_gps")
            if st.button("🧪 KIỂM TRA GIẢ LẬP",key="guide_demo_ld"):
                if can_demo_install(scenario,photo,gps):
                    st.success("Ví dụ đã đủ điều kiện mở bước báo lắp xong. "
                               "Trong thực tế vẫn phải lắp xong, xác nhận "
                               "đúng điểm/SKU và gửi báo cáo thật.")
                else:
                    st.warning("Chưa đủ điều kiện báo lắp xong: "
                               "cần hàng được nhận đủ, ảnh và GPS.")
    st.divider()
    st.caption("Cần trợ giúp? Liên hệ ADMIN phụ trách dự án. "
               "Không chia sẻ mật khẩu hay mã truy cập riêng với người khác.")
    st.code(GUIDE_URL,language=None)
