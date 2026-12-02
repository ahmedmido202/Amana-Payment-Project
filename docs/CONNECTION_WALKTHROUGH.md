# فهم connection.py على طريقة الفيديو

## الاستيراد والإعدادات

json يحوّل قاموس المعاملة إلى نص JSON.
os يقرأ متغيرات البيئة، وload_dotenv يحمّل ملف .env الموجود بجانب الكود.
CONNECTION_STRING وEVENT_HUBNAME هما الاسمان المستخدمان في كود المدرّب.

## دالة send_to_event_hub

تستقبل payment_data، وهي قاموس معاملة أو قائمة قواميس لدفعة معاملات.
كل قاموس يحتوي على نفس الـ١٣ حقلًا المستخدمة في الـBulk.

1. عند تعطيل SEND_TO_EVENT_HUB ترجع simulation لتجربة الواجهة محليًا.
2. تقرأ إعدادات Event Hubs وتتحقق من وجودها.
3. تنشئ producer باستخدام EventHubProducerClient.from_connection_string.
4. تنشئ event_batch باستخدام producer.create_batch.
5. تحوّل كل معاملة إلى JSON باستخدام json.dumps.
6. تنشئ EventData وتضيفه إلى event_batch.
7. ترسل الدفعة باستخدام producer.send_batch.
8. ترجع sent عند نجاح استدعاء الإرسال.
9. عند حدوث خطأ ترجع False، ويتعامل api.py معها كخطأ 503.
10. finally يغلق producer بعد المحاولة، حتى لو حصل خطأ أثناء تجهيز الدفعة أو إرسالها.

إضافة القائمة هدفها الاحتفاظ بزر توليد ١٠ معاملات. المعاملة المفردة تُرسل كحدث واحد بالشكل المعتاد.
لم نحتفظ بوسيط batch_size في دالة الاتصال لأنه لم يكن مستخدمًا في الكود الذي أرسلته.
حد عدد المعاملات تحدده واجهة الـAPI من ١ إلى ١٠٠.

## الجزء الأخير من الملف

شرط __name__ == "__main__" يعمل عند تشغيل connection.py مباشرة.
يستورد generate_payment_transaction من data.py، ويطبع المعاملة ثم يستدعي send_to_event_hub.
عند استيراد الدالة من api.py، يُستخدم تعريف الدالة دون تنفيذ هذا المثال.

## فرق نوع البيانات بين الأجزاء

المولّد يرجع قاموس JSON جاهزًا، مع تحويل Decimal والتوقيت من خلال models.py.
الـAPI يتحقق من المدخلات اليدوية باستخدام Transaction، ثم يمرّر قاموس JSON إلى الاتصال.
بالتالي json.dumps داخل connection.py يعمل على المعاملات اليدوية والمولّدة بنفس الطريقة.

## التشغيل

~~~bash
.venv/bin/python connection.py
~~~

ولتجربة الموقع كاملًا.

~~~bash
bash run_mac.command
~~~

الأمر داخل السكربت أصبح uvicorn api:app.
