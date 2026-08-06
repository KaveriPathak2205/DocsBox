import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { useTheme } from '@/src/theme/ThemeProvider';
import { FONTS } from '@/src/theme/tokens';

/**
 * Docs[Box] wordmark with the rotated yellow marker highlight on the "[Box]" part.
 */
export function Brand({ size = 22, testID }: { size?: number; testID?: string }) {
  const { theme } = useTheme();
  return (
    <View style={styles.row} testID={testID ?? 'brand-logo'}>
      <Text style={[styles.docs, { color: theme.text, fontSize: size, fontFamily: FONTS.displayBold }]}>
        Docs
      </Text>
      <View style={[styles.markerWrap, { backgroundColor: theme.brand }]}>
        <Text style={[styles.markerText, { color: theme.brandInk, fontSize: size, fontFamily: FONTS.displayBold }]}>
          Box
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'flex-end' },
  docs: { letterSpacing: -0.5 },
  markerWrap: {
    paddingHorizontal: 6,
    paddingVertical: 0,
    borderTopLeftRadius: 3,
    borderTopRightRadius: 9,
    borderBottomLeftRadius: 4,
    borderBottomRightRadius: 10,
    transform: [{ rotate: '-1.5deg' }],
    marginLeft: 1,
  },
  markerText: { letterSpacing: -0.5, lineHeight: undefined },
});
