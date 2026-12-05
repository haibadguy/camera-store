ALTER TABLE products
    ADD COLUMN sku VARCHAR(40) UNIQUE,
    ADD COLUMN asin VARCHAR(10) UNIQUE CHECK (asin ~ '^[A-Z0-9]{10}$'),
    ADD COLUMN brand VARCHAR(80),
    ADD COLUMN mount VARCHAR(80);

-- ASIN lấy từ mô hình seed 1. Giá VND và tồn kho dưới đây là dữ liệu bán hàng demo.
INSERT INTO products (sku, asin, brand, mount, name, category, description, image_url, price, stock, featured)
VALUES
    ('NIKON-DX-55-200-VR', 'B01DZP4UAM', 'Nikon', 'Nikon F', 'Nikon AF-S DX 55–200mm f/4–5.6G ED VR', 'Ống kính',
     'Ống kính zoom DX ngàm Nikon F. Phiên bản đóng hộp trắng trong dữ liệu mô hình.', '', 2490000, 5, TRUE),
    ('NIKON-DX-35-F18G', 'B00V8VMLA2', 'Nikon', 'Nikon F', 'Nikon AF-S DX 35mm f/1.8G', 'Ống kính',
     'Ống kính tiêu cự cố định 35 mm cho hệ Nikon DX.', '', 2990000, 3, TRUE),
    ('CANON-40D-EF-28-135', 'B000V9CQJI', 'Canon', 'Canon EF', 'Canon EOS 40D + EF 28–135mm', 'Máy ảnh',
     'Bộ thân DSLR Canon EOS 40D và ống EF 28–135mm f/3.5–5.6 IS USM.', '', 4190000, 2, FALSE);
