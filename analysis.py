import pandas as pd
import json
import plotly
import plotly.express as px
import plotly.graph_objs as go
import numpy as np
from sklearn.linear_model import LinearRegression

COLUMN_MAP = {
    'date': ['Date', 'date', 'Order Date', 'Transaction Date', 'تاريخ', 'التاريخ', 'الوقت'],
    'channel': ['Channel', 'Source', 'Platform', 'Campaign Source', 'القناة', 'المصدر', 'المنصة', 'المنطقة', 'المكان', 'المحافظة', 'البلد', 'Region'],
    'ad_spend': ['Ad Spend', 'Cost', 'Spend', 'Budget', 'Amount Spent', 'تكلفة', 'المصروفات', 'الإنفاق', 'سعر الوحدة', 'الثمن', 'Price', 'السعر'],
    'impressions': ['Impressions', 'Views', 'Reach', 'عدد الظهور', 'مرات الظهور'],
    'clicks': ['Clicks', 'Click Count', 'Taps', 'النقرات', 'عدد النقرات'],
    'conversions': ['Conversions', 'Orders', 'Purchases', 'Leads', 'التحويلات', 'الطلبات', 'الكمية', 'العدد', 'كم واحد', 'الكمية المباعة', 'Quantity'],
    'revenue': ['Revenue', 'Sales', 'Income', 'Total Sales', 'الإيرادات', 'المبيعات', 'الدخل', 'الاجمالي', 'إجمالي المبيعات', 'كله كام', 'الحساب', 'Total'],
    'customer_type': ['Customer Type', 'Client Type', 'User Type', 'New / Returning', 'نوع العميل', 'عميل جديد', 'عميل حالي'],
    'service_category': ['Service Category', 'Product Category', 'Category', 'نوع الخدمة', 'الفئة', 'المنتج', 'الصنف', 'الحاجة', 'السلعة', 'Product', 'النوع', 'قسم'],
    'profit': ['الربح', 'المكسب', 'طلعلي كام', 'صافي الربح', 'Profit']
}

def map_columns(df):
    """
    Maps diverse column names (Arabic/English) to standard internal keys.
    """
    df_new = df.copy()
    
    # Strip whitespace from column names
    df_new.columns = [col.strip() for col in df_new.columns]
    
    rename_dict = {}
    for standard_name, aliases in COLUMN_MAP.items():
        for col in df_new.columns:
            if col in aliases:
                rename_dict[col] = standard_name
                break
    
    df_new = df_new.rename(columns=rename_dict)
    return df_new

def check_data_health(df):
    """
    Analyzes dataset quality/health.
    Returns: { score: int, issues: list, stats: dict }
    """
    issues = []
    score = 100
    
    # 1. Missing Values
    missing_total = df.isnull().sum().sum()
    if missing_total > 0:
        score -= 10
        issues.append(f"Found {missing_total} missing cells across the dataset.")
        
    # 2. Duplicate Rows
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        score -= 10
        issues.append(f"Found {duplicates} duplicate rows.")
        
    # 3. Column Count Check
    if len(df.columns) < 3:
        score -= 10
        issues.append("Dataset has very few columns (less than 3), limiting analysis depth.")
        
    # 4. Success Checks
    if score == 100:
        issues.append("Data quality looks excellent! No obvious issues found.")
        
    return {
        "score": max(0, score),
        "issues": issues,
        "missing_count": int(missing_total),
        "duplicate_count": int(duplicates)
    }

def generate_detailed_report(df):
    """
    Generates a comprehensive AI-written report with 4 specific sections, in both EN and AR.
    Returns: { 'en': {...}, 'ar': {...} }
    """
    report = {
        'en': { 'business_story': "", 'pnl_breakdown': "", 'ai_opinion': "", 'deep_dive': "" },
        'ar': { 'business_story': "", 'pnl_breakdown': "", 'ai_opinion': "", 'deep_dive': "" }
    }
    
    try:
        total_rows = len(df)
        
        # 1. Detailed Business Story (BILINGUAL)
        # EN
        story_parts_en = []
        story_parts_en.append(f"The analysis covers a dataset of <strong>{total_rows:,}</strong> transaction records.")
        # AR
        story_parts_ar = []
        story_parts_ar.append(f"يغطي هذا التحليل مجموعة بيانات تحتوي على <strong>{total_rows:,}</strong> سجل معاملة.")
        
        if 'revenue' in df.columns:
            total_rev = df['revenue'].sum()
            avg_rev = df['revenue'].mean()
            # EN
            story_parts_en.append(f"During this period, the business generated a total revenue of <strong>${total_rev:,.2f}</strong>.")
            story_parts_en.append(f"The average transaction value stood at <strong>${avg_rev:,.2f}</strong>.")
            # AR
            story_parts_ar.append(f"خلال هذه الفترة، حقق النشاط التجاري إجمالي إيرادات قدره <strong>${total_rev:,.2f}</strong>.")
            story_parts_ar.append(f"وبلغ متوسط قيمة المعاملة الواحدة <strong>${avg_rev:,.2f}</strong>.")
            
            if 'date' in df.columns:
                try:
                    df['date'] = pd.to_datetime(df['date'], errors='coerce')
                    min_date = df['date'].min().strftime('%Y-%m-%d')
                    max_date = df['date'].max().strftime('%Y-%m-%d')
                    # EN
                    story_parts_en.append(f"Activity was recorded from <strong>{min_date}</strong> to <strong>{max_date}</strong>.")
                    # AR
                    story_parts_ar.append(f"تم تسجيل النشاط من تاريخ <strong>{min_date}</strong> إلى <strong>{max_date}</strong>.")
                except:
                    pass
        else:
            story_parts_en.append("Revenue data was not explicitly found, so the focus is on engagement metrics.")
            story_parts_ar.append("لم يتم العثور على بيانات الإيرادات بشكل صريح، لذا ينصب التركيز على مقاييس التفاعل.")
            
        if 'channel' in df.columns:
            top_channel = df['channel'].mode()[0]
            # EN
            story_parts_en.append(f"The dominant channel driving volume was <strong>{top_channel}</strong>, indicating a strong foothold in that specific market segment.")
            # AR
            story_parts_ar.append(f"كانت القناة المهيمنة التي تقود الحجم هي <strong>{top_channel}</strong>، مما يشير إلى وجود قوي في هذا القطاع السوقي المحدد.")
            
        report['en']['business_story'] = " ".join(story_parts_en)
        report['ar']['business_story'] = " ".join(story_parts_ar)
        
        # 2. Profit & Loss Breakdown (BILINGUAL)
        pnl_parts_en = []
        pnl_parts_ar = []
        
        if 'profit' in df.columns:
            total_profit = df['profit'].sum()
            # EN
            pnl_parts_en.append(f"The total net profit realized is <strong>${total_profit:,.2f}</strong>.")
            # AR
            pnl_parts_ar.append(f"إجمالي صافي الربح المحقق هو <strong>${total_profit:,.2f}</strong>.")
            
            if total_profit > 0:
                pnl_parts_en.append("The business is currently operating at a net profit.")
                pnl_parts_ar.append("يعمل النشاط التجاري حاليًا بربح صافي.")
            else:
                pnl_parts_en.append("The business is currently operating at a net loss. Immediate cost-cutting or revenue optimization strategies are recommended.")
                pnl_parts_ar.append("يعمل النشاط التجاري حاليًا بخسارة صافية. يوصى باستراتيجيات فورية لخفض التكاليف أو تحسين الإيرادات.")
                
        elif 'revenue' in df.columns and 'ad_spend' in df.columns:
            # Estimate Gross Margin
            total_rev = df['revenue'].sum()
            total_spend = df['ad_spend'].sum()
            gross_margin = total_rev - total_spend
            roi = ((gross_margin) / total_spend * 100) if total_spend > 0 else 0
            
            # EN
            pnl_parts_en.append(f"While explicit profit data is missing, we can calculate a conceptual Gross Margin (Revenue - Ad Spend) of <strong>${gross_margin:,.2f}</strong>.")
            pnl_parts_en.append(f"Total Ad Spend was <strong>${total_spend:,.2f}</strong> against Revenue of <strong>${total_rev:,.2f}</strong>.")
            pnl_parts_en.append(f"This reflects a Return on Ad Spend (ROAS) of roughly <strong>{roi:.1f}%</strong>.")
            # AR
            pnl_parts_ar.append(f"على الرغم من عدم وجود بيانات ربح صريحة، يمكننا حساب هامش إجمالي تقديري (الإيرادات - الإنفاق الإعلاني) قدره <strong>${gross_margin:,.2f}</strong>.")
            pnl_parts_ar.append(f"بلغ إجمالي الإنفاق الإعلاني <strong>${total_spend:,.2f}</strong> مقابل إيرادات قدرها <strong>${total_rev:,.2f}</strong>.")
            pnl_parts_ar.append(f"يعكس هذا عائدًا على الإنفاق الإعلاني (ROAS) يبلغ تقريبًا <strong>{roi:.1f}%</strong>.")
        else:
            pnl_parts_en.append("Insufficient financial data columns (Profit, or Revenue & Ad Spend) to generate a P&L breakdown.")
            pnl_parts_ar.append("لا توجد بيانات مالية كافية (الربح، أو الإيرادات والإنفاق الإعلاني) لإنشاء تفصيل للأرباح والخسائر.")
            
        report['en']['pnl_breakdown'] = " ".join(pnl_parts_en)
        report['ar']['pnl_breakdown'] = " ".join(pnl_parts_ar)
        
        # 3. AI Expert Opinion (BILINGUAL)
        ai_parts_en = []
        ai_parts_ar = []
        
        if 'ad_spend' in df.columns and 'revenue' in df.columns:
            corr = df['ad_spend'].corr(df['revenue'])
            if pd.notna(corr):
                strength_en = "strong" if abs(corr) > 0.7 else "moderate" if abs(corr) > 0.3 else "weak"
                direction_en = "positive" if corr > 0 else "negative"
                
                # Translation mapping
                strength_ar = "قوي" if abs(corr) > 0.7 else "متوسط" if abs(corr) > 0.3 else "ضعيف"
                direction_ar = "إيجابي" if corr > 0 else "سلبي"
                
                # EN
                ai_parts_en.append(f"My mode analysis detects a <strong>{strength_en} {direction_en} correlation ({corr:.2f})</strong> between Ad Spend and Revenue.")
                if strength_en == "strong" and direction_en == "positive":
                    ai_parts_en.append("This suggests that your ad scaling strategy is effective; increasing budget reliably predicts higher revenue.")
                elif direction_en == "negative":
                    ai_parts_en.append("This is an anomaly. Higher spend is correlating with lower revenue, suggesting ad fatigue or inefficient targeting.")

                # AR
                ai_parts_ar.append(f"يكتشف تحليلي <strong>ارتباطًا {direction_ar}ًا {strength_ar}ًا ({corr:.2f})</strong> بين الإنفاق الإعلاني والإيرادات.")
                if strength_en == "strong" and direction_en == "positive":
                    ai_parts_ar.append("يشير هذا إلى أن استراتيجية توسيع إعلاناتك فعالة؛ فزيادة الميزانية تتنبأ بشكل موثوق بإيرادات أعلى.")
                elif direction_en == "negative":
                    ai_parts_ar.append("هذا أمر غير معتاد. زيادة الإنفاق ترتبط بانخفاض الإيرادات، مما يشير إلى إرهاق إعلاني أو استهداف غير فعال.")
        
        if 'conversions' in df.columns and 'clicks' in df.columns:
             # Proxy for conversion rate
             cr = df['conversions'].sum() / df['clicks'].sum() if df['clicks'].sum() > 0 else 0
             
             # EN
             ai_parts_en.append(f"The overall Conversion Rate is approximately <strong>{cr:.2%}</strong>.")
             if cr < 0.02:
                 ai_parts_en.append("This is relatively low for e-commerce benchmarks. I recommend reviewing landing page experience.")
             elif cr > 0.05:
                 ai_parts_en.append("This is an exceptional conversion rate, indicating high product-market fit.")
            
             # AR
             ai_parts_ar.append(f"معدل التحويل الإجمالي يبلغ تقريبًا <strong>{cr:.2%}</strong>.")
             if cr < 0.02:
                 ai_parts_ar.append("هذا المعدل منخفض نسبيًا مقارنة بمعايير التجارة الإلكترونية. أوصي بمراجعة تجربة الصفحة المقصودة.")
             elif cr > 0.05:
                 ai_parts_ar.append("هذا معدل تحويل استثنائي، مما يشير إلى ملاءمة عالية للمنتج مع السوق.")
                 
        if not ai_parts_en:
             ai_parts_en.append("My models require more numerical data (Ad Spend, Revenue, Clicks) to form a strong opinion. Currently, data patterns are inconclusive.")
             ai_parts_ar.append("تتطلب نماذجي المزيد من البيانات الرقمية (الإنفاق، الإيرادات، النقرات) لتكوين رأي قوي. حاليًا، أنماط البيانات غير حاسمة.")
             
        report['en']['ai_opinion'] = " ".join(ai_parts_en)
        report['ar']['ai_opinion'] = " ".join(ai_parts_ar)
        
        # 4. Deep Dive Analysis (BILINGUAL)
        dive_parts_en = []
        dive_parts_ar = []
        
        if 'channel' in df.columns and 'revenue' in df.columns:
            channel_perf = df.groupby('channel')['revenue'].sum().sort_values(ascending=False)
            best_ch = channel_perf.index[0]
            worst_ch = channel_perf.index[-1]
            
            # EN
            dive_parts_en.append(f"When breaking down performance by channel, <strong>{best_ch}</strong> is the clear leader, contributing the most to top-line revenue.")
            dive_parts_en.append(f"Conversely, <strong>{worst_ch}</strong> is underperforming in terms of raw revenue contribution.")
            dive_parts_en.append("Allocating budget from underperformers to the top channel could immediately improve ROI.")
            
            # AR
            dive_parts_ar.append(f"عند تحليل الأداء حسب القناة، تبرز <strong>{best_ch}</strong> كقائد واضح، حيث تساهم بأكبر قدر في إجمالي الإيرادات.")
            dive_parts_ar.append(f"على العكس من ذلك، تعاني <strong>{worst_ch}</strong> من ضعف الأداء من حيث المساهمة في الإيرادات.")
            dive_parts_ar.append("قد يؤدي إعادة تخصيص الميزانية من القنوات ضعيفة الأداء إلى القناة الأفضل إلى تحسين العائد على الاستثمار فورًا.")
            
        elif 'customer_type' in df.columns:
            type_counts = df['customer_type'].value_counts(normalize=True)
            top_type = type_counts.index[0]
            pct = type_counts.iloc[0] * 100
            
            # EN
            dive_parts_en.append(f"The customer base is heavily skewed towards <strong>{top_type}</strong> customers ({pct:.1f}%).")
            dive_parts_en.append("Diversifying the customer acquisition strategy might be needed to reduce dependency on this single segment.")
            
            # AR
            dive_parts_ar.append(f"قاعدة العملاء منحازة بشكل كبير نحو عملاء <strong>{top_type}</strong> ({pct:.1f}%).")
            dive_parts_ar.append("قد تكون هناك حاجة لتنويع استراتيجية اكتساب العملاء لتقليل الاعتماد على هذا الشريحة الواحدة.")
            
        else:
             dive_parts_en.append("Deep dive analysis requires categorical segments (like Channel or Customer Type) crossed with performance metrics.")
             dive_parts_ar.append("يتطلب التحليل المعمق شرائح فئوية (مثل القناة أو نوع العميل) مقارنة بمقاييس الأداء.")
             
        report['en']['deep_dive'] = " ".join(dive_parts_en)
        report['ar']['deep_dive'] = " ".join(dive_parts_ar)
        
    except Exception as e:
        print(f"Error generating report: {e}")
        report['en']['business_story'] = "Analysis failed to generate."
        report['ar']['business_story'] = "فشل إنشاء التحليل."
        
    return report

def generate_smart_narrative(df):
    """
    Generates bilingual quick summary (backwards compatible but now returns both languages).
    Returns: { 'en': str, 'ar': str }
    """
    report = generate_detailed_report(df)
    return {
        'en': report['en']['business_story'],
        'ar': report['ar']['business_story']
    }

def ai_predict_revenue(df):
    """
    Enhanced AI Revenue Prediction with Profit/Loss indicator.
    Returns: { 
        'actual': [], 
        'predicted': [], 
        'prediction_value': float, 
        'available': bool,
        'is_profit': bool,
        'profit_loss_label_en': str,
        'profit_loss_label_ar': str
    }
    """
    try:
        # Check if required columns exist
        required = ['ad_spend', 'impressions', 'clicks', 'conversions', 'revenue']
        if not all(col in df.columns for col in required):
            return {"available": False}

        # Prepare Data
        model_df = df[required].dropna()
        if len(model_df) < 5:
            return {"available": False}

        X = model_df[['ad_spend', 'impressions', 'clicks', 'conversions']]
        y = model_df['revenue']

        # Train Model
        model = LinearRegression()
        model.fit(X, y)

        # Predictions
        predictions = model.predict(X)
        
        # Latest Prediction
        sample_input = X.mean().values.reshape(1, -1)
        latest_pred = model.predict(sample_input)[0]
        
        # Calculate average ad spend to determine profit/loss
        avg_spend = df['ad_spend'].mean() if 'ad_spend' in df.columns else 0
        
        # Determine if prediction represents profit or loss
        # If predicted revenue > average spend, it's profit; otherwise loss
        is_profit = latest_pred > avg_spend
        
        # Labels for UI
        if is_profit:
            profit_loss_label_en = "Expected Profit"
            profit_loss_label_ar = "ربح متوقع"
        else:
            profit_loss_label_en = "Expected Loss"
            profit_loss_label_ar = "خسارة متوقعة"

        return {
            "available": True,
            "actual": y.tolist(),
            "predicted": predictions.tolist(),
            "prediction_value": round(latest_pred, 2),
            "is_profit": is_profit,
            "profit_loss_label_en": profit_loss_label_en,
            "profit_loss_label_ar": profit_loss_label_ar
        }
    except Exception as e:
        print(f"AI Model Error: {e}")
        return {"available": False}

def process_file(filepath):
    """
    Reads CSV or Excel file and returns a DataFrame.
    """
    try:
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath, encoding='utf-8-sig')
        elif filepath.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(filepath)
        else:
            return None
        
        # Normalize Column Names
        df = map_columns(df)
        
        # Ensure numeric columns are actually numbers
        numeric_cols = ['ad_spend', 'impressions', 'clicks', 'conversions', 'revenue', 'price', 'profit']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    except Exception as e:
        print(f"Error reading file: {e}")
        return None

def get_preview(df):
    """
    Returns the first 10 rows and shape of the dataframe.
    """
    return {
        "headers": df.columns.tolist(),
        "rows": df.head(10).values.tolist(),
        "total_rows": df.shape[0],
        "total_cols": df.shape[1]
    }

def get_general_stats(df):
    """
    Returns general stats visible to all users.
    """
    stats = {
        "total_rows": len(df),
        "total_cols": len(df.columns),
        "channels": df['channel'].unique().tolist() if 'channel' in df.columns else [],
        "service_categories": df['service_category'].unique().tolist() if 'service_category' in df.columns else []
    }
    return stats

def analyze_data(df, user_plan):
    """
    Performs analysis based on user plan.
    """
    analysis = {}
    
    # --- BASIC ANALYSIS (Free Users) ---
    # 1. Customer Type Distribution
    if 'customer_type' in df.columns:
        fig = px.pie(df, names='customer_type', title='Customer Type Distribution')
        analysis['customer_type_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
    # 2. Channel Distribution (Impressions)
    if 'channel' in df.columns and 'impressions' in df.columns:
        fig = px.bar(df, x='channel', y='impressions', title='Impressions by Channel')
        analysis['channel_impressions_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    # AI Prediction with enhanced profit/loss indicator
    analysis['ai_prediction'] = "Not enough data"
    analysis['ai_is_profit'] = None
    analysis['ai_profit_label_en'] = ""
    analysis['ai_profit_label_ar'] = ""
    
    ai_results = ai_predict_revenue(df)
    if ai_results['available']:
        analysis['ai_prediction'] = ai_results['prediction_value']
        analysis['ai_is_profit'] = ai_results['is_profit']
        analysis['ai_profit_label_en'] = ai_results['profit_loss_label_en']
        analysis['ai_profit_label_ar'] = ai_results['profit_loss_label_ar']

    # --- ADVANCED ANALYSIS (Paid Users Only) ---
    if user_plan == 'paid':
        # 3. Revenue by Channel
        if 'channel' in df.columns and 'revenue' in df.columns:
            fig = px.bar(df, x='channel', y='revenue', title='Revenue by Channel', color='channel')
            analysis['revenue_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
        # 4. Conversion Rate vs Ad Spend
        if 'ad_spend' in df.columns and 'conversions' in df.columns:
            fig = px.scatter(df, x='ad_spend', y='conversions', title='Ad Spend vs Conversions', trendline="ols")
            analysis['spend_vs_conv_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
        # 5. ROI Calculation
        if 'revenue' in df.columns and 'ad_spend' in df.columns:
            total_revenue = df['revenue'].sum()
            total_spend = df['ad_spend'].sum()
            roi = ((total_revenue - total_spend) / total_spend) * 100 if total_spend > 0 else 0
            analysis['roi'] = round(roi, 2)
            analysis['total_revenue'] = total_revenue
            analysis['total_spend'] = total_spend

        # AI Chart (Paid Only)
        if ai_results['available']:
            fig = go.Figure()
            fig.add_trace(go.Scatter(y=ai_results['actual'], mode='lines+markers', name='Actual Revenue'))
            fig.add_trace(go.Scatter(y=ai_results['predicted'], mode='lines', name='AI Predicted'))
            fig.update_layout(title='AI Revenue Forecast Accuracy', xaxis_title='Sample index', yaxis_title='Revenue')
            analysis['ai_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    else:
        # Free users: Indicate restricted status
        analysis['ai_restricted'] = True

    return analysis
