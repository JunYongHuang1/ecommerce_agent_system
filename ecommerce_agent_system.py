"""
============================================================
电商商品详情页自动优化 Agent 系统
E-commerce Product Detail Page Auto-Optimization Agent System
============================================================

系统架构：
1. DiagnosisAgent    - 诊断 Agent：扫描现有商品页，识别流量流失点
2. GenerationAgent   - 生成 Agent：基于诊断结果，长链推理生成优化内容
3. AdaptationAgent   - 适配 Agent：自动调整格式适配淘宝/京东/抖音/拼多多
4. ABTestAgent       - A/B 测试 Agent：发布测试、追踪效果、反馈优化
5. ProductPageOptimizationSystem - 主控制器：编排多 Agent 协作

核心逻辑流（长链推理）：
用户画像分析 → 痛点匹配 → 卖点排序 → 文案生成 → SEO 优化 → 多平台适配 → A/B 测试验证
"""

import json
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
import re
from datetime import datetime
import random


# ============================================================
# 数据模型定义
# ============================================================

class Platform(Enum):
    """电商平台枚举"""
    TAOBAO = "淘宝"
    JD = "京东"
    DOUYIN = "抖音"
    PDD = "拼多多"

class RiskLevel(Enum):
    """风险等级"""
    LOW = "低"
    MEDIUM = "中"
    HIGH = "高"
    CRITICAL = "严重"

@dataclass
class Product:
    """商品数据模型"""
    sku_id: str
    name: str
    category: str
    price: float
    original_price: float
    parameters: Dict[str, str] = field(default_factory=dict)
    user_reviews: List[str] = field(default_factory=list)
    current_description: str = ""
    platform: Platform = Platform.TAOBAO

@dataclass
class DiagnosisResult:
    """诊断结果"""
    issues: List[Dict]
    bounce_rate: float
    missing_keywords: List[str]
    weak_selling_points: List[str]
    score: float  # 0-100

@dataclass
class GeneratedContent:
    """生成内容"""
    title: str
    subtitle: str
    selling_points: List[str]
    detail_html: str
    seo_keywords: List[str]
    platform: Platform
    version: str = "v1"

@dataclass
class ABTestResult:
    """A/B 测试结果"""
    version_a_ctr: float
    version_b_ctr: float
    version_a_cvr: float
    version_b_cvr: float
    winner: str
    improvement_pct: float


# ============================================================
# Agent 基类
# ============================================================

class BaseAgent:
    """Agent 基类"""
    def __init__(self, name: str):
        self.name = name
        self.memory: List[Dict] = []

    def log(self, action: str, data: Dict):
        """记录操作日志"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "action": action,
            "data": data
        })

    def execute(self, *args, **kwargs):
        raise NotImplementedError


# ============================================================
# 1. 诊断 Agent - 扫描现有商品页问题
# ============================================================

class DiagnosisAgent(BaseAgent):
    """
    诊断 Agent
    功能：扫描现有商品页，识别流量流失点
    """

    def __init__(self):
        super().__init__("DiagnosisAgent")
        self.benchmarks = {
            "avg_bounce_rate": 0.45,
            "min_title_length": 15,
            "optimal_image_count": 8,
            "key_sections": ["卖点", "参数", "售后", "评价"]
        }
        self.high_value_keywords = [
            "正品保证", "官方旗舰店", "限时优惠", "包邮", "7天无理由",
            "爆款", "网红同款", "明星推荐", "黑科技", "升级款"
        ]

    def execute(self, product: Product) -> DiagnosisResult:
        """
        执行诊断
        长链推理：页面结构分析 → 内容质量评估 → 关键词覆盖检查 → 用户行为预测
        """
        self.log("start_diagnosis", {"sku": product.sku_id})

        issues = []

        # 1. 标题质量检查
        title_score = self._analyze_title(product.name)
        if title_score < 60:
            issues.append({
                "type": "标题质量低",
                "detail": f"标题得分 {title_score}/100，建议增加卖点关键词",
                "risk": RiskLevel.HIGH.value
            })

        # 2. 卖点缺失检查
        weak_points = self._identify_weak_selling_points(product)

        # 3. SEO 关键词覆盖检查
        missing_keywords = self._check_seo_coverage(product)

        # 4. 价格吸引力分析
        discount_rate = (product.original_price - product.price) / product.original_price
        if discount_rate < 0.1:
            issues.append({
                "type": "价格优势不明显",
                "detail": f"折扣率仅 {discount_rate:.1%}，建议设置促销",
                "risk": RiskLevel.MEDIUM.value
            })

        # 5. 用户评价情感分析
        sentiment_score = self._analyze_reviews(product.user_reviews)
        if sentiment_score < 0.6:
            issues.append({
                "type": "评价 sentiment 偏低",
                "detail": f"情感得分 {sentiment_score:.2f}，需优化产品或服务",
                "risk": RiskLevel.HIGH.value
            })

        # 计算综合得分
        bounce_rate = self._estimate_bounce_rate(issues, title_score, sentiment_score)
        score = max(0, 100 - len(issues) * 15 - bounce_rate * 30)

        result = DiagnosisResult(
            issues=issues,
            bounce_rate=bounce_rate,
            missing_keywords=missing_keywords,
            weak_selling_points=weak_points,
            score=round(score, 1)
        )

        self.log("diagnosis_complete", {
            "score": score,
            "issues_count": len(issues)
        })

        return result

    def _analyze_title(self, title: str) -> float:
        """分析标题质量"""
        score = 0
        if len(title) >= self.benchmarks["min_title_length"]:
            score += 30
        keyword_count = sum(1 for kw in self.high_value_keywords if kw in title)
        score += min(keyword_count * 10, 40)
        if any(c in title for c in ["【", "「", "★", "◆"]):
            score += 15
        if re.search(r'\d', title):
            score += 15
        return min(score, 100)

    def _identify_weak_selling_points(self, product: Product) -> List[str]:
        """识别薄弱卖点"""
        weak = []
        desc = product.current_description.lower()
        selling_dimensions = {
            "功能": ["功能", "性能", "效果", "作用"],
            "材质": ["材质", "材料", "面料", "成分"],
            "场景": ["场景", "适用", "适合", "用于"],
            "服务": ["售后", "保修", "服务", "保障"],
            "价格": ["优惠", "折扣", "特价", "性价比"]
        }
        for dimension, keywords in selling_dimensions.items():
            if not any(kw in desc for kw in keywords):
                weak.append(dimension)
        return weak

    def _check_seo_coverage(self, product: Product) -> List[str]:
        """检查 SEO 关键词覆盖"""
        desc = product.current_description
        return [kw for kw in self.high_value_keywords if kw not in desc]

    def _analyze_reviews(self, reviews: List[str]) -> float:
        """简化版情感分析"""
        if not reviews:
            return 0.5
        positive_words = ["好", "不错", "满意", "喜欢", "推荐", "值", "棒"]
        negative_words = ["差", "不好", "失望", "垃圾", "后悔", "假", "坏"]
        total_score = 0
        for review in reviews:
            pos = sum(1 for w in positive_words if w in review)
            neg = sum(1 for w in negative_words if w in review)
            if pos + neg > 0:
                total_score += pos / (pos + neg)
            else:
                total_score += 0.5
        return total_score / len(reviews)

    def _estimate_bounce_rate(self, issues, title_score, sentiment) -> float:
        """估算跳出率"""
        base_rate = 0.45
        base_rate += len(issues) * 0.05
        base_rate += (100 - title_score) / 100 * 0.15
        base_rate += (1 - sentiment) * 0.1
        return min(base_rate, 0.95)


# ============================================================
# 2. 生成 Agent - 基于诊断结果生成优化内容
# ============================================================

class GenerationAgent(BaseAgent):
    """
    生成 Agent
    功能：基于商品参数、用户评价、竞品爆款文案，生成多版本详情页
    长链推理：用户画像分析 → 痛点匹配 → 卖点排序 → 文案生成 → SEO 优化
    """

    def __init__(self):
        super().__init__("GenerationAgent")
        self.templates = self._load_templates()

    def _load_templates(self) -> Dict:
        """加载文案模板库"""
        return {
            "title_patterns": [
                "【{highlight}】{brand} {product_name} {benefit} {price_tag}",
                "{product_name}｜{benefit} {scene} {highlight}",
                "【{price_tag}】{product_name} {feature} 送{gift}"
            ],
            "selling_point_templates": [
                "🔥 {feature}：{benefit}，{evidence}",
                "✅ {feature}：{benefit}，{comparison}",
                "💡 {feature}：{benefit}，{user_quote}",
                "🎯 {feature}：{benefit}，{guarantee}"
            ],
            "section_templates": {
                "痛点引入": "是不是经常遇到{problem}？{product_name}专为解决这个烦恼而生！",
                "卖点展示": "{selling_points}",
                "参数对比": "{parameter_table}",
                "用户评价": "{review_highlights}",
                "售后保障": "{guarantee_content}",
                "行动号召": "{cta}"
            }
        }

    def execute(self, product: Product, diagnosis: DiagnosisResult) -> GeneratedContent:
        """执行内容生成"""
        self.log("start_generation", {"sku": product.sku_id, "score": diagnosis.score})

        # Step 1: 构建用户画像
        persona = self._build_persona(product, diagnosis)

        # Step 2: 痛点匹配与卖点排序
        ranked_selling_points = self._rank_selling_points(product, diagnosis, persona)

        # Step 3: 生成标题
        title = self._generate_title(product, ranked_selling_points, diagnosis)

        # Step 4: 生成卖点文案
        selling_points = self._generate_selling_points(ranked_selling_points, product)

        # Step 5: 生成完整详情页 HTML
        detail_html = self._generate_detail_html(product, selling_points, diagnosis)

        # Step 6: SEO 关键词优化
        seo_keywords = self._optimize_seo(product, diagnosis)

        content = GeneratedContent(
            title=title,
            subtitle=f"{product.name} - {ranked_selling_points[0]['benefit'] if ranked_selling_points else ''}",
            selling_points=[sp["text"] for sp in selling_points],
            detail_html=detail_html,
            seo_keywords=seo_keywords,
            platform=product.platform
        )

        self.log("generation_complete", {
            "title_length": len(title),
            "selling_points_count": len(selling_points)
        })

        return content

    def _build_persona(self, product: Product, diagnosis: DiagnosisResult) -> Dict:
        """构建用户画像"""
        if product.price < 50:
            price_sensitivity = "高"
            age_range = "18-25"
        elif product.price < 200:
            price_sensitivity = "中"
            age_range = "25-35"
        else:
            price_sensitivity = "低"
            age_range = "30-45"

        concerns = []
        for review in product.user_reviews[:20]:
            if "质量" in review:
                concerns.append("质量")
            if "价格" in review or "贵" in review:
                concerns.append("性价比")
            if "快递" in review or "物流" in review:
                concerns.append("物流速度")

        return {
            "age_range": age_range,
            "price_sensitivity": price_sensitivity,
            "top_concerns": list(set(concerns)) or ["质量", "价格"],
            "platform": product.platform.value
        }

    def _rank_selling_points(self, product: Product, diagnosis: DiagnosisResult, persona: Dict) -> List[Dict]:
        """排序卖点（长链推理核心）"""
        potential_points = []

        # 从参数提取
        for key, value in product.parameters.items():
            potential_points.append({
                "feature": key,
                "value": value,
                "source": "参数",
                "type": "功能"
            })

        # 从评价提取
        review_keywords = self._extract_review_keywords(product.user_reviews)
        for kw, freq in review_keywords.items():
            potential_points.append({
                "feature": kw,
                "value": f"用户提及{freq}次",
                "source": "评价",
                "type": "口碑"
            })

        # 评分排序
        for point in potential_points:
            score = 0
            if any(concern in point["feature"] for concern in persona["top_concerns"]):
                score += 30
            if point["source"] == "评价":
                score += 20
            if point["type"] == "口碑":
                score += 25
            if persona["price_sensitivity"] == "高" and any(w in point["feature"] for w in ["优惠", "便宜", "性价比"]):
                score += 25
            point["score"] = score

        ranked = sorted(potential_points, key=lambda x: x.get("score", 0), reverse=True)[:6]

        enriched = []
        for i, point in enumerate(ranked):
            benefit = self._generate_benefit_text(point, product)
            enriched.append({
                "feature": point["feature"],
                "benefit": benefit,
                "evidence": point.get("value", ""),
                "priority": i + 1,
                "type": point["type"]
            })

        return enriched

    def _extract_review_keywords(self, reviews: List[str]) -> Dict[str, int]:
        """从评价中提取关键词"""
        keywords = {}
        for review in reviews:
            words = re.findall(r'[\u4e00-\u9fa5]{2,4}', review)
            for word in words:
                if len(word) >= 2 and word not in ["这个", "非常", "真的", "感觉"]:
                    keywords[word] = keywords.get(word, 0) + 1
        return {k: v for k, v in keywords.items() if v >= 2}

    def _generate_benefit_text(self, point: Dict, product: Product) -> str:
        """生成卖点利益点文案"""
        feature = point["feature"]
        benefit_map = {
            "材质": "亲肤舒适，久用不变形",
            "功能": "一键操作，省心省力",
            "容量": "大容量设计，满足全家需求",
            "续航": "超长待机，告别频繁充电",
            "防水": "IPX7级防水，无惧水洗",
            "静音": "低噪运行，不打扰休息"
        }
        for key, value in benefit_map.items():
            if key in feature:
                return value
        return f"优质{feature}，品质保障"

    def _generate_title(self, product: Product, selling_points: List[Dict], diagnosis: DiagnosisResult) -> str:
        """生成商品标题"""
        top_point = selling_points[0] if selling_points else {"feature": "高品质", "benefit": "值得信赖"}

        discount = (product.original_price - product.price) / product.original_price
        if discount >= 0.3:
            price_tag = f"限时{int(discount*100)}%OFF"
        elif discount >= 0.1:
            price_tag = f"立减{product.original_price - product.price:.0f}元"
        else:
            price_tag = "新品上市"

        patterns = self.templates["title_patterns"]
        pattern = random.choice(patterns)

        title = pattern.format(
            highlight=top_point["feature"],
            brand="",
            product_name=product.name[:15],
            benefit=top_point["benefit"][:10],
            price_tag=price_tag,
            feature=top_point["feature"],
            scene="居家必备",
            gift="运费险"
        )

        if len(title) > 30:
            title = title[:27] + "..."

        return title

    def _generate_selling_points(self, ranked_points: List[Dict], product: Product) -> List[Dict]:
        """生成卖点文案列表"""
        templates = self.templates["selling_point_templates"]
        selling_points = []

        for i, point in enumerate(ranked_points[:5]):
            template = templates[i % len(templates)]

            if point["type"] == "口碑":
                evidence = "98%用户好评"
                comparison = "远超同类产品"
                user_quote = f"\"{point['feature']}真的很棒\""
                guarantee = "不满意包退"
            else:
                evidence = f"实测{point.get('evidence', '优质')}"
                comparison = "比上一代提升30%"
                user_quote = "\"用了就回不去\""
                guarantee = "官方质保2年"

            text = template.format(
                feature=point["feature"],
                benefit=point["benefit"],
                evidence=evidence,
                comparison=comparison,
                user_quote=user_quote,
                guarantee=guarantee
            )

            selling_points.append({
                "text": text,
                "priority": point["priority"],
                "type": point["type"]
            })

        return selling_points

    def _generate_detail_html(self, product: Product, selling_points: List[Dict], diagnosis: DiagnosisResult) -> str:
        """生成详情页 HTML"""
        sections = []
        templates = self.templates["section_templates"]

        problem = diagnosis.weak_selling_points[0] if diagnosis.weak_selling_points else "选择困难"
        sections.append(f"<div class='section pain-point'>{templates['痛点引入'].format(problem=problem, product_name=product.name)}</div>")

        sp_html = "<ul>" + "".join([f"<li>{sp['text']}</li>" for sp in selling_points]) + "</ul>"
        sections.append(f"<div class='section selling-points'>{sp_html}</div>")

        params_html = "<table>" + "".join([f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in product.parameters.items()]) + "</table>"
        sections.append(f"<div class='section parameters'>{params_html}</div>")

        if product.user_reviews:
            reviews_html = "<blockquote>" + "</blockquote><blockquote>".join(product.user_reviews[:3]) + "</blockquote>"
            sections.append(f"<div class='section reviews'>{reviews_html}</div>")

        guarantee = "7天无理由退换 | 官方质保 | 正品保证 | 运费险"
        sections.append(f"<div class='section guarantee'>{guarantee}</div>")

        cta = f"<button class='cta'>立即抢购 - 仅需 ¥{product.price}</button>"
        sections.append(f"<div class='section cta'>{cta}</div>")

        return "\n".join(sections)

    def _optimize_seo(self, product: Product, diagnosis: DiagnosisResult) -> List[str]:
        """SEO 关键词优化"""
        base_keywords = [product.category, product.name.split()[0] if product.name else product.category]
        seo_keywords = base_keywords + diagnosis.missing_keywords[:5]
        long_tail = [
            f"{product.category}推荐",
            f"{product.category}哪个牌子好",
            f"性价比高的{product.category}",
            f"{product.category}评测"
        ]
        return list(set(seo_keywords + long_tail))[:10]


# ============================================================
# 3. 适配 Agent - 多平台格式适配
# ============================================================

class AdaptationAgent(BaseAgent):
    """
    适配 Agent
    功能：自动调整格式与话术以符合各平台规则
    """

    def __init__(self):
        super().__init__("AdaptationAgent")
        self.platform_rules = self._load_platform_rules()

    def _load_platform_rules(self) -> Dict:
        """加载各平台规则"""
        return {
            Platform.TAOBAO: {
                "max_title_length": 30,
                "preferred_format": "图文混排",
                "emphasis_style": "【】强调",
                "cta_style": "直接促销",
                "image_ratio": "3:4",
                "forbidden_words": ["最好", "第一", "国家级"]
            },
            Platform.JD: {
                "max_title_length": 50,
                "preferred_format": "参数对比",
                "emphasis_style": "数据化",
                "cta_style": "品质承诺",
                "image_ratio": "1:1",
                "forbidden_words": ["最便宜", "绝对", "永久"]
            },
            Platform.DOUYIN: {
                "max_title_length": 20,
                "preferred_format": "短视频脚本感",
                "emphasis_style": "情绪感染",
                "cta_style": "紧迫感",
                "image_ratio": "9:16",
                "forbidden_words": ["全网最低", "假一赔万"]
            },
            Platform.PDD: {
                "max_title_length": 30,
                "preferred_format": "拼团氛围",
                "emphasis_style": "价格冲击",
                "cta_style": "社交裂变",
                "image_ratio": "1:1",
                "forbidden_words": ["原价", "虚假"]
            }
        }

    def execute(self, content: GeneratedContent, target_platform: Platform) -> GeneratedContent:
        """执行平台适配"""
        self.log("start_adaptation", {
            "from_platform": content.platform.value,
            "to_platform": target_platform.value
        })

        rules = self.platform_rules[target_platform]

        adapted_title = self._adapt_title(content.title, rules)
        adapted_points = self._adapt_selling_points(content.selling_points, rules)
        adapted_html = self._adapt_html(content.detail_html, rules)

        adapted_title = self._compliance_check(adapted_title, rules["forbidden_words"])
        adapted_points = [self._compliance_check(p, rules["forbidden_words"]) for p in adapted_points]

        adapted_content = GeneratedContent(
            title=adapted_title,
            subtitle=content.subtitle,
            selling_points=adapted_points,
            detail_html=adapted_html,
            seo_keywords=content.seo_keywords,
            platform=target_platform,
            version=f"{content.version}-{target_platform.value}"
        )

        self.log("adaptation_complete", {
            "title_length": len(adapted_title),
            "platform": target_platform.value
        })

        return adapted_content

    def _adapt_title(self, title: str, rules: Dict) -> str:
        """适配标题"""
        max_len = rules["max_title_length"]

        if rules["emphasis_style"] == "【】强调":
            if not title.startswith("【"):
                title = "【爆款】" + title
        elif rules["emphasis_style"] == "数据化":
            title = re.sub(r'【.*?】', '', title)
            title = f"{title} | 好评率98%"
        elif rules["emphasis_style"] == "情绪感染":
            title = re.sub(r'【.*?】', '', title)
            title = f"🔥{title} 真的绝了！"
        elif rules["emphasis_style"] == "价格冲击":
            title = re.sub(r'【.*?】', '', title)
            title = f"【惊爆价】{title}"

        return title[:max_len]

    def _adapt_selling_points(self, points: List[str], rules: Dict) -> List[str]:
        """适配卖点话术"""
        adapted = []
        for point in points:
            if rules["cta_style"] == "直接促销":
                point = point.replace("💡", "🎁").replace("🎯", "⚡")
            elif rules["cta_style"] == "品质承诺":
                point = point.replace("🔥", "✓").replace("💡", "★")
            elif rules["cta_style"] == "紧迫感":
                point = point + "（仅剩3小时）"
            elif rules["cta_style"] == "社交裂变":
                point = point + "[拼团再减10元]"
            adapted.append(point)
        return adapted

    def _adapt_html(self, html: str, rules: Dict) -> str:
        """适配 HTML 结构"""
        if rules["preferred_format"] == "短视频脚本感":
            html = html.replace("<div class='section", "<div class='section video-friendly")
        elif rules["preferred_format"] == "参数对比":
            html = html.replace("<table>", "<table class='comparison-table'>")
        return html

    def _compliance_check(self, text: str, forbidden_words: List[str]) -> str:
        """合规检查"""
        for word in forbidden_words:
            text = text.replace(word, "*" * len(word))
        return text


# ============================================================
# 4. A/B 测试 Agent - 持续优化
# ============================================================

class ABTestAgent(BaseAgent):
    """
    A/B 测试 Agent
    功能：自动发布测试版本，追踪效果，反馈优化
    """

    def __init__(self):
        super().__init__("ABTestAgent")
        self.test_history: List[Dict] = []

    def execute(self, product: Product, version_a: GeneratedContent, version_b: GeneratedContent) -> ABTestResult:
        """执行 A/B 测试（模拟）"""
        self.log("start_ab_test", {
            "sku": product.sku_id,
            "versions": [version_a.version, version_b.version]
        })

        score_a = self._predict_performance(version_a, product)
        score_b = self._predict_performance(version_b, product)

        ctr_a = 0.03 + score_a * 0.001
        ctr_b = 0.03 + score_b * 0.001
        cvr_a = 0.02 + score_a * 0.0005
        cvr_b = 0.02 + score_b * 0.0005

        if score_b > score_a:
            winner = version_b.version
            improvement = (score_b - score_a) / score_a * 100
        else:
            winner = version_a.version
            improvement = (score_a - score_b) / score_b * 100 if score_b > 0 else 0

        result = ABTestResult(
            version_a_ctr=round(ctr_a, 4),
            version_b_ctr=round(ctr_b, 4),
            version_a_cvr=round(cvr_a, 4),
            version_b_cvr=round(cvr_b, 4),
            winner=winner,
            improvement_pct=round(improvement, 2)
        )

        self.test_history.append({
            "sku": product.sku_id,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })

        self.log("ab_test_complete", {
            "winner": winner,
            "improvement": f"{improvement:.1f}%"
        })

        return result

    def _predict_performance(self, content: GeneratedContent, product: Product) -> float:
        """预测内容表现得分"""
        score = 50
        if len(content.title) >= 15:
            score += 10
        if any(c in content.title for c in ["【", "★", "🔥"]):
            score += 5
        score += min(len(content.selling_points) * 3, 15)
        score += min(len(content.seo_keywords) * 2, 10)
        if content.platform == product.platform:
            score += 10
        discount = (product.original_price - product.price) / product.original_price
        score += discount * 20
        return min(score, 100)

    def generate_feedback(self, result: ABTestResult) -> Dict:
        """生成优化反馈"""
        return {
            "winner_version": result.winner,
            "key_improvements": [
                f"CTR 提升 {abs(result.version_b_ctr - result.version_a_ctr):.2%}",
                f"CVR 提升 {abs(result.version_b_cvr - result.version_a_cvr):.2%}"
            ],
            "recommendations": [
                "保留优胜版本的标题结构",
                "强化高转化卖点的话术",
                "持续测试新的行动号召文案"
            ]
        }


# ============================================================
# 5. 主控制器 - 多 Agent 协作编排
# ============================================================

class ProductPageOptimizationSystem:
    """
    商品详情页自动优化系统主控制器
    协调多 Agent 协作完成全流程优化
    """

    def __init__(self):
        self.diagnosis_agent = DiagnosisAgent()
        self.generation_agent = GenerationAgent()
        self.adaptation_agent = AdaptationAgent()
        self.ab_test_agent = ABTestAgent()
        self.execution_log: List[Dict] = []

    def optimize(self, product: Product, target_platforms: List[Platform] = None) -> Dict:
        """
        执行完整优化流程
        流程：诊断 → 生成 → 适配 → A/B 测试 → 反馈优化
        """
        if target_platforms is None:
            target_platforms = [product.platform]

        print(f"\n{'='*60}")
        print(f"🚀 开始优化商品: {product.name} (SKU: {product.sku_id})")
        print(f"{'='*60}\n")

        # Step 1: 诊断
        print("📊 Step 1: 诊断 Agent 分析现有页面...")
        diagnosis = self.diagnosis_agent.execute(product)
        self._print_diagnosis(diagnosis)

        # Step 2: 生成优化内容
        print("\n✍️  Step 2: 生成 Agent 创建优化内容...")
        content = self.generation_agent.execute(product, diagnosis)
        self._print_content(content)

        # Step 3: 多平台适配
        print("\n🔄 Step 3: 适配 Agent 进行多平台适配...")
        adapted_contents = {}
        for platform in target_platforms:
            adapted = self.adaptation_agent.execute(content, platform)
            adapted_contents[platform.value] = adapted
            print(f"   ✓ 已适配 {platform.value}")

        # Step 4: A/B 测试
        print("\n🧪 Step 4: A/B 测试 Agent 验证效果...")
        original_content = GeneratedContent(
            title=product.name,
            subtitle="",
            selling_points=[product.current_description[:50]] if product.current_description else ["暂无描述"],
            detail_html=product.current_description,
            seo_keywords=[],
            platform=product.platform,
            version="original"
        )

        ab_result = self.ab_test_agent.execute(product, original_content, content)
        self._print_ab_result(ab_result)

        # Step 5: 生成反馈
        feedback = self.ab_test_agent.generate_feedback(ab_result)

        result = {
            "sku_id": product.sku_id,
            "product_name": product.name,
            "diagnosis": {
                "score": diagnosis.score,
                "issues_count": len(diagnosis.issues),
                "bounce_rate": diagnosis.bounce_rate
            },
            "generated_content": {
                "title": content.title,
                "selling_points_count": len(content.selling_points),
                "seo_keywords": content.seo_keywords
            },
            "adapted_platforms": list(adapted_contents.keys()),
            "ab_test": {
                "winner": ab_result.winner,
                "improvement_pct": ab_result.improvement_pct,
                "ctr_improvement": abs(ab_result.version_b_ctr - ab_result.version_a_ctr)
            },
            "feedback": feedback,
            "agent_logs": self._collect_logs()
        }

        print(f"\n{'='*60}")
        print(f"✅ 优化完成！预计转化率提升: {ab_result.improvement_pct:.1f}%")
        print(f"{'='*60}\n")

        return result

    def _print_diagnosis(self, diagnosis: DiagnosisResult):
        print(f"   页面健康得分: {diagnosis.score}/100")
        print(f"   预估跳出率: {diagnosis.bounce_rate:.1%}")
        print(f"   发现问题: {len(diagnosis.issues)} 个")
        for issue in diagnosis.issues:
            print(f"   ⚠️  [{issue['risk']}] {issue['type']}: {issue['detail']}")
        if diagnosis.missing_keywords:
            print(f"   缺失关键词: {', '.join(diagnosis.missing_keywords[:5])}")

    def _print_content(self, content: GeneratedContent):
        print(f"   生成标题: {content.title}")
        print(f"   卖点数量: {len(content.selling_points)}")
        print(f"   SEO关键词: {', '.join(content.seo_keywords[:5])}")
        print(f"   核心卖点:")
        for i, sp in enumerate(content.selling_points[:3], 1):
            print(f"      {i}. {sp}")

    def _print_ab_result(self, result: ABTestResult):
        print(f"   版本 A (原始) CTR: {result.version_a_ctr:.2%} | CVR: {result.version_a_cvr:.2%}")
        print(f"   版本 B (优化) CTR: {result.version_b_ctr:.2%} | CVR: {result.version_b_cvr:.2%}")
        print(f"   🏆 优胜版本: {result.winner}")
        print(f"   📈 预计提升: {result.improvement_pct:.1f}%")

    def _collect_logs(self) -> List[Dict]:
        logs = []
        for agent in [self.diagnosis_agent, self.generation_agent,
                      self.adaptation_agent, self.ab_test_agent]:
            logs.extend(agent.memory)
        return logs


# ============================================================
# 演示：完整运行示例
# ============================================================

def demo():
    """演示完整流程"""
    product = Product(
        sku_id="SKU20240501A001",
        name="智能空气炸锅家用大容量",
        category="厨房电器",
        price=199.0,
        original_price=399.0,
        parameters={
            "容量": "5.5L",
            "功率": "1500W",
            "材质": "食品级不粘涂层",
            "功能": "炸/烤/烘/解冻",
            "控制方式": "触控屏+APP",
            "安全": "过热自动断电"
        },
        user_reviews=[
            "容量很大，全家够用，炸鸡翅特别好吃",
            "操作简单，老人也会用，清洗方便",
            "比烤箱快多了，省油健康",
            "外观好看，放在厨房很高级",
            "噪音有点大，但是可以接受",
            "性价比很高，推荐购买",
            "烤红薯绝了，软糯香甜",
            "APP控制很方便，预设菜单多"
        ],
        current_description="智能空气炸锅，大容量，多功能，健康烹饪",
        platform=Platform.TAOBAO
    )

    system = ProductPageOptimizationSystem()
    result = system.optimize(
        product=product,
        target_platforms=[Platform.TAOBAO, Platform.JD, Platform.DOUYIN]
    )

    print("\n" + "="*60)
    print("📋 完整优化报告（JSON 格式）:")
    print("="*60)
    print(json.dumps(result, ensure_ascii=False, indent=2))

    return result


if __name__ == "__main__":
    result = demo()
