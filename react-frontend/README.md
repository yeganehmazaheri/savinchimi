# Savin Chimie Hormoz Chatbot - React Frontend

این پروژه فرانت‌اند React برای چت‌بات شرکت ساوین شیمی هرمز است.

## نصب و راه‌اندازی

### نصب وابستگی‌ها
```bash
npm install
```

### اجرای پروژه در حالت Development
```bash
npm start
```
برنامه روی [http://localhost:3000](http://localhost:3000) اجرا می‌شود.

### ساخت نسخه Production
```bash
npm run build
```
فایل‌های build شده در پوشه `build/` قرار می‌گیرند.

## اتصال به بک‌اند

این پروژه به طور خودکار به بک‌اند Flask که روی `http://localhost:5000` اجرا می‌شود متصل می‌گردد (تنظیمات proxy در package.json).

اطمینان حاصل کنید که بک‌اند Flask در حال اجرا است:
```bash
cd ..
python app.py
```

## ویژگی‌ها

- چت بات هوشمند با قابلیت streaming
- رابط کاربری مدرن و زیبا
- پشتیبانی از Markdown
- نمایش وضعیت آنلاین/آفلاین
- پیشنهادات سریع برای سوالات رایج
- انیمیشن‌های روان
- طراحی واکنش‌گرا (Responsive)
