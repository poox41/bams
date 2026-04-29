// src/utils/license.js

// 计算距离到期多少天
export function daysBetween(notAfter) {
    if (!notAfter) return 0;
    const now = new Date();
    const end = new Date(notAfter);
    const delta = end.getTime() - now.getTime();
    return Math.ceil(delta / (1000 * 60 * 60 * 24));
}

// 返回 { status: 'expired'|'nearly'|'', days }
export function getLicenseStatusType(notAfter, threshold = 7) {
    const days = daysBetween(notAfter);
    if (days <= 0) return { status: 'expired', days: 0 };
    if (days > 0 && days <= threshold) return { status: 'nearly', days };
    return { status: '', days };
}
