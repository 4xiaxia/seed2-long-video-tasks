import { cn } from '@/lib/cn';

describe('cn utility', () => {
  it('should combine multiple class names', () => {
    expect(cn('class1', 'class2', 'class3')).toBe('class1 class2 class3');
  });

  it('should handle conditional classes', () => {
    const isActive = true;
    const isDisabled = false;

    expect(cn('base', isActive && 'active', isDisabled && 'disabled')).toBe('base active');
  });

  it('should merge conflicting Tailwind classes', () => {
    // tailwind-merge should keep the last value for conflicting utilities
    expect(cn('px-2', 'px-4')).toBe('px-4');
  });

  it('should handle arrays of classes', () => {
    expect(cn(['class1', 'class2'], 'class3')).toBe('class1 class2 class3');
  });

  it('should handle object notation', () => {
    expect(cn({ 'class1': true, 'class2': false, 'class3': true })).toBe('class1 class3');
  });

  it('should handle undefined and null values', () => {
    expect(cn('class1', undefined, 'class2', null, 'class3')).toBe('class1 class2 class3');
  });

  it('should handle empty strings', () => {
    expect(cn('class1', '', 'class2')).toBe('class1 class2');
  });

  it('should deduplicate classes', () => {
    expect(cn('class1', 'class2', 'class1')).toBe('class1 class2');
  });

  it('should handle complex Tailwind class merging', () => {
    expect(cn('bg-red-500', 'bg-blue-500')).toBe('bg-blue-500');
    expect(cn('text-sm', 'text-lg')).toBe('text-lg');
    expect(cn('p-4', 'px-2')).toBe('p-4 px-2');
  });

  it('should handle hover and focus variants correctly', () => {
    expect(cn('hover:bg-red-500', 'hover:bg-blue-500')).toBe('hover:bg-blue-500');
  });
});
