export const categoryRules = [
  ["Food", /\b(food|swiggy|zomato|groceries|restaurant)\b/i],
  ["Transport", /\b(uber|ola|metro|fuel|petrol|bus|train)\b/i],
  ["Bills & Utilities", /\b(electricity|power|water|gas|cylinder|wifi|broadband|internet|airtel|jio|vi|bsnl|mobile|recharge|bill|rent|maintenance|dth)\b/i,],
  ["Shopping",/\b(amazon|flipkart|myntra|ajio|meesho|nykaa|ikea|decathlon|clothes|clothing|shirt|shoes|apparel|electronics|gadget|mall|store)\b/i,],
  ["Entertainment",/\b(netflix|spotify|youtube|prime|hotstar|jiocinema|movie|cinema|pvr|inox|game|gaming|steam|concert|ticket|tickets|club|bar|pub)\b/i,],
  ["Health & Fitness",/\b(pharmacy|medical|medicine|doctor|hospital|clinic|lab|test|checkup|gym|fitness|yoga|protein|supplement|pharmeasy|1mg|apollo)\b/i,],
  ["Education",/\b(course|udemy|coursera|book|books|tuition|college|university|exam|fee|fees|stationery|notebook|pen|subscription)\b/i,],
  ["Travel & Hotels",/\b(hotel|oyo|airbnb|makemytrip|goibibo|booking|trip|vacation|resort|lodge|stay)\b/i,],
  ["Transfers & Finance",/\b(upi|transfer|sent|received|loan|emi|sip|mutual\s*fund|insurance|tax|atm|withdrawal|deposit)\b/i,],
  ["Income",/\b(salary|bonus|dividend|interest|refund|reimbursement|gift|commission|freelance|freelancer|pocket money)\b/i,]
];

export function suggestCategory(description, type) {
  if (type !== "expense") return "";
  return categoryRules.find(([, keywords]) => keywords.test(description))?.[0] ?? "";
}
