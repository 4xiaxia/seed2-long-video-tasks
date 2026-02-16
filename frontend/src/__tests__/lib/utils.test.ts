import {
  formatTime,
  formatFileSize,
  formatDuration,
  formatDate,
  formatRelativeTime,
  clamp,
  range,
  validateEmail,
  validatePassword,
  truncate,
  pluralize,
  parseVideoDimensions,
  getVideoAspectRatio,
} from '@/lib/utils';

describe('formatTime', () => {
  it('should format seconds with milliseconds', () => {
    expect(formatTime(125.75)).toBe('2:05.75');
  });

  it('should format time with hours', () => {
    expect(formatTime(3665.5)).toBe('1:01:05.50');
  });

  it('should pad single digits correctly', () => {
    expect(formatTime(5.05)).toBe('0:05.05');
  });

  it('should handle zero', () => {
    expect(formatTime(0)).toBe('0:00.00');
  });

  it('should handle fractional seconds', () => {
    expect(formatTime(0.99)).toBe('0:00.99');
  });
});

describe('formatFileSize', () => {
  it('should format bytes', () => {
    expect(formatFileSize(500)).toBe('500 Bytes');
  });

  it('should format KB', () => {
    expect(formatFileSize(1024)).toBe('1 KB');
  });

  it('should format MB', () => {
    expect(formatFileSize(1024 * 1024)).toBe('1 MB');
  });

  it('should format GB', () => {
    expect(formatFileSize(1024 * 1024 * 1024)).toBe('1 GB');
  });

  it('should handle zero bytes', () => {
    expect(formatFileSize(0)).toBe('0 Bytes');
  });

  it('should round to 2 decimal places', () => {
    expect(formatFileSize(1536)).toBe('1.5 KB');
  });
});

describe('formatDuration', () => {
  it('should format seconds only', () => {
    expect(formatDuration(45)).toBe('45s');
  });

  it('should format minutes and seconds', () => {
    expect(formatDuration(125)).toBe('2m 5s');
  });

  it('should format hours, minutes, and seconds', () => {
    expect(formatDuration(3665)).toBe('1h 1m 5s');
  });

  it('should handle zero', () => {
    expect(formatDuration(0)).toBe('0s');
  });
});

describe('formatDate', () => {
  it('should format ISO string date', () => {
    const result = formatDate('2024-01-15T10:30:00Z');
    expect(result).toContain('Jan');
    expect(result).toContain('15');
    expect(result).toContain('2024');
  });

  it('should format Date object', () => {
    const date = new Date('2024-01-15T10:30:00Z');
    const result = formatDate(date);
    expect(result).toContain('Jan');
    expect(result).toContain('15');
    expect(result).toContain('2024');
  });
});

describe('formatRelativeTime', () => {
  it('should return "Just now" for recent times', () => {
    const now = new Date();
    expect(formatRelativeTime(now)).toBe('Just now');
  });

  it('should return minutes ago', () => {
    const fiveMinutesAgo = new Date(Date.now() - 5 * 60 * 1000);
    expect(formatRelativeTime(fiveMinutesAgo)).toBe('5 minutes ago');
  });

  it('should return hours ago', () => {
    const twoHoursAgo = new Date(Date.now() - 2 * 60 * 60 * 1000);
    expect(formatRelativeTime(twoHoursAgo)).toBe('2 hours ago');
  });

  it('should return days ago', () => {
    const threeDaysAgo = new Date(Date.now() - 3 * 24 * 60 * 60 * 1000);
    expect(formatRelativeTime(threeDaysAgo)).toBe('3 days ago');
  });

  it('should return formatted date for dates over 7 days', () => {
    const longAgo = new Date(Date.now() - 10 * 24 * 60 * 60 * 1000);
    const result = formatRelativeTime(longAgo);
    expect(result).not.toContain('days ago');
  });
});

describe('clamp', () => {
  it('should clamp value to minimum', () => {
    expect(clamp(5, 10, 20)).toBe(10);
  });

  it('should clamp value to maximum', () => {
    expect(clamp(25, 10, 20)).toBe(20);
  });

  it('should return value if within range', () => {
    expect(clamp(15, 10, 20)).toBe(15);
  });
});

describe('range', () => {
  it('should generate range from start to end', () => {
    expect(range(0, 5)).toEqual([0, 1, 2, 3, 4]);
  });

  it('should generate range with custom step', () => {
    expect(range(0, 10, 2)).toEqual([0, 2, 4, 6, 8]);
  });

  it('should handle negative ranges', () => {
    expect(range(-3, 2)).toEqual([-3, -2, -1, 0, 1]);
  });
});

describe('validateEmail', () => {
  it('should validate correct email', () => {
    expect(validateEmail('test@example.com')).toBe(true);
  });

  it('should reject email without @', () => {
    expect(validateEmail('testexample.com')).toBe(false);
  });

  it('should reject email without domain', () => {
    expect(validateEmail('test@')).toBe(false);
  });

  it('should reject email without extension', () => {
    expect(validateEmail('test@example')).toBe(false);
  });

  it('should reject email with spaces', () => {
    expect(validateEmail('test @example.com')).toBe(false);
  });
});

describe('validatePassword', () => {
  it('should validate strong password', () => {
    const result = validatePassword('Test1234');
    expect(result.valid).toBe(true);
    expect(result.errors).toHaveLength(0);
  });

  it('should reject short password', () => {
    const result = validatePassword('Test12');
    expect(result.valid).toBe(false);
    expect(result.errors).toContain('Password must be at least 8 characters long');
  });

  it('should reject password without uppercase', () => {
    const result = validatePassword('test1234');
    expect(result.valid).toBe(false);
    expect(result.errors).toContain('Password must contain at least one uppercase letter');
  });

  it('should reject password without lowercase', () => {
    const result = validatePassword('TEST1234');
    expect(result.valid).toBe(false);
    expect(result.errors).toContain('Password must contain at least one lowercase letter');
  });

  it('should reject password without number', () => {
    const result = validatePassword('TestTest');
    expect(result.valid).toBe(false);
    expect(result.errors).toContain('Password must contain at least one number');
  });

  it('should return multiple errors for weak password', () => {
    const result = validatePassword('test');
    expect(result.valid).toBe(false);
    expect(result.errors.length).toBeGreaterThan(1);
  });
});

describe('truncate', () => {
  it('should truncate long string', () => {
    expect(truncate('This is a long string', 10)).toBe('This is a ...');
  });

  it('should not truncate short string', () => {
    expect(truncate('Short', 10)).toBe('Short');
  });

  it('should handle exact length', () => {
    expect(truncate('Exactly10!', 10)).toBe('Exactly10!');
  });
});

describe('pluralize', () => {
  it('should return singular for count of 1', () => {
    expect(pluralize(1, 'item')).toBe('item');
  });

  it('should return plural for count of 0', () => {
    expect(pluralize(0, 'item')).toBe('items');
  });

  it('should return plural for count greater than 1', () => {
    expect(pluralize(5, 'item')).toBe('items');
  });

  it('should use custom plural form', () => {
    expect(pluralize(2, 'child', 'children')).toBe('children');
  });
});

describe('parseVideoDimensions', () => {
  it('should parse 9:16 aspect ratio', () => {
    expect(parseVideoDimensions('9:16')).toEqual({ width: 1080, height: 1920 });
  });

  it('should parse 1:1 aspect ratio', () => {
    expect(parseVideoDimensions('1:1')).toEqual({ width: 1080, height: 1080 });
  });

  it('should parse 4:5 aspect ratio', () => {
    expect(parseVideoDimensions('4:5')).toEqual({ width: 1080, height: 1350 });
  });

  it('should parse 16:9 aspect ratio', () => {
    expect(parseVideoDimensions('16:9')).toEqual({ width: 1920, height: 1080 });
  });

  it('should return default for unknown aspect ratio', () => {
    expect(parseVideoDimensions('21:9')).toEqual({ width: 1080, height: 1920 });
  });
});

describe('getVideoAspectRatio', () => {
  it('should calculate 16:9 ratio', () => {
    expect(getVideoAspectRatio(1920, 1080)).toBe('16:9');
  });

  it('should calculate 9:16 ratio', () => {
    expect(getVideoAspectRatio(1080, 1920)).toBe('9:16');
  });

  it('should calculate 1:1 ratio', () => {
    expect(getVideoAspectRatio(1080, 1080)).toBe('1:1');
  });

  it('should calculate 4:3 ratio', () => {
    expect(getVideoAspectRatio(800, 600)).toBe('4:3');
  });
});
