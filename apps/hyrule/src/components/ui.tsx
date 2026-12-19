import type { ReactNode } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View, type ViewStyle } from 'react-native';

export const colors = {
  bg: '#F4F6F2',
  card: '#FFFFFF',
  text: '#1A1F1C',
  muted: '#5D6B63',
  primary: '#1E6B45', // Hyrule green
  gold: '#C9A227',
  error: '#B3261E',
  border: '#E1E6E0',
};

/**
 * True at the accessibility text sizes (like SwiftUI's `isAccessibilitySize`). React Native maps the largest
 * standard size (XXXL) to a font scale of 1.353 and the smallest accessibility size to 1.786.
 */
export function useAccessibilityTextSize() {
  return useWindowDimensions().fontScale > 1.5;
}

/** Money stays on one line and shrinks to fit rather than breaking mid-number ("$3,11 / 2.05", B-14). */
export const moneyFits = { numberOfLines: 1, adjustsFontSizeToFit: true, minimumFontScale: 0.5 } as const;

/** Titles wrap to at most 2 lines and shrink to fit rather than breaking a word ("Hyrul / e", B-06). */
export const titleFits = { numberOfLines: 2, adjustsFontSizeToFit: true, minimumFontScale: 0.5 } as const;

/**
 * Text inputs stop growing where Lorule's do: its fields use @ScaledMetric(relativeTo: .body), and
 * UIFontMetrics.scaledValue(for: 17) is 48 pt at the largest accessibility size (not the body font's 53 pt).
 * React Native's own multiplier reaches 3.571× there and pushes "link@hyrule.test" past the field's width
 * ("link@hyrul…", B-18).
 */
export const inputFits = { maxFontSizeMultiplier: 48 / 17 } as const;

/**
 * Scrollable screen body. Automatic insets keep content clear of the (iOS 26 glass) header and of the keyboard,
 * so fields and buttons below the keyboard can still be scrolled to at large text sizes (B-05), as in SwiftUI.
 */
export function Screen({ children }: { children: ReactNode }) {
  return (
    <ScrollView
      style={{ backgroundColor: colors.bg }}
      contentContainerStyle={styles.screen}
      contentInsetAdjustmentBehavior="automatic"
      automaticallyAdjustKeyboardInsets
      keyboardShouldPersistTaps="handled"
    >
      {children}
    </ScrollView>
  );
}

export function Card({ children, style, testID }: { children: ReactNode; style?: ViewStyle; testID?: string }) {
  return (
    <View testID={testID} style={[styles.card, style]}>
      {children}
    </View>
  );
}

type ButtonProps = {
  title: string;
  onPress: () => void;
  testID: string;
  /** What VoiceOver says, when the visible title alone is ambiguous (e.g. "Buy Rupee" for a "Buy" button). */
  accessibilityLabel?: string;
  disabled?: boolean;
  variant?: 'primary' | 'secondary';
  compact?: boolean;
};

export function Button({ title, onPress, testID, accessibilityLabel, disabled, variant = 'primary', compact }: ButtonProps) {
  const secondary = variant === 'secondary';
  return (
    <Pressable
      testID={testID}
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel}
      accessibilityState={{ disabled: !!disabled }}
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [
        styles.button,
        compact && styles.buttonCompact,
        secondary ? styles.buttonSecondary : styles.buttonPrimary,
        disabled && styles.buttonDisabled,
        pressed && !disabled && { opacity: 0.8 },
      ]}
    >
      <Text style={[styles.buttonText, secondary && { color: colors.primary }]}>{title}</Text>
    </Pressable>
  );
}

export function ErrorText({ testID, children }: { testID: string; children: ReactNode }) {
  return (
    <Text testID={testID} style={styles.error} accessibilityRole="alert">
      {children}
    </Text>
  );
}

export const styles = StyleSheet.create({
  screen: { padding: 20, gap: 16 },
  card: {
    backgroundColor: colors.card,
    borderRadius: 16,
    padding: 16,
    borderWidth: StyleSheet.hairlineWidth,
    borderColor: colors.border,
    gap: 8,
  },
  label: { fontSize: 13, color: colors.muted, fontWeight: '600', textTransform: 'uppercase' },
  body: { fontSize: 16, color: colors.text },
  muted: { fontSize: 15, color: colors.muted },
  big: { fontSize: 34, fontWeight: '700', color: colors.text },
  input: {
    backgroundColor: colors.card,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 12,
    paddingHorizontal: 14,
    paddingVertical: 12,
    fontSize: 17,
    color: colors.text,
  },
  row: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 12 },
  stack: { alignItems: 'flex-start' },
  button: { borderRadius: 12, paddingVertical: 14, paddingHorizontal: 18, alignItems: 'center' },
  buttonCompact: { paddingVertical: 8, paddingHorizontal: 14 },
  buttonPrimary: { backgroundColor: colors.primary },
  buttonSecondary: { backgroundColor: 'transparent', borderWidth: 1, borderColor: colors.primary },
  buttonDisabled: { opacity: 0.4 },
  buttonText: { color: '#FFFFFF', fontSize: 16, fontWeight: '600' },
  error: { color: colors.error, fontSize: 15 },
});
