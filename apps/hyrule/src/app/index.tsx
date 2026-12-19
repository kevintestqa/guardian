// Login screen.
import { useRouter } from 'expo-router';
import { useState } from 'react';
import { Text, TextInput, View } from 'react-native';

import { Button, colors, ErrorText, inputFits, Screen, styles, titleFits } from '@/components/ui';
import { t } from '@/i18n';
import { fixtures, ids } from '@/lib/contract';
import { useWallet } from '@/state/wallet';

export default function Login() {
  const router = useRouter();
  const wallet = useWallet();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);

  const submit = () => {
    const trimmed = email.trim();
    if (!trimmed || !password) {
      setError(t('login.error.missing'));
      return;
    }
    if (trimmed.toLowerCase() !== fixtures.user.email || password !== fixtures.user.password) {
      setError(t('login.error.wrong'));
      return;
    }
    setError(null);
    wallet.signIn();
    router.replace('/balance');
  };

  return (
    <Screen>
      <View style={{ alignItems: 'center', gap: 6, marginTop: 48, marginBottom: 24 }}>
        {/* Decorative: gold like Lorule's (B-01), hidden from VoiceOver (B-07) */}
        <Text style={{ fontSize: 44, color: colors.gold }} accessible={false} aria-hidden>
          ▲
        </Text>
        <Text
          testID={ids.appTitle}
          style={[styles.big, { color: colors.primary, textAlign: 'center' }]}
          accessibilityRole="header"
          {...titleFits}
        >
          {t('login.title')}
        </Text>
        <Text testID={ids.loginDemoHint} style={styles.muted}>
          {t('login.demoHint', { email: fixtures.user.email, password: fixtures.user.password })}
        </Text>
      </View>

      <TextInput
        testID={ids.loginEmailInput}
        style={styles.input}
        {...inputFits}
        placeholder={t('login.email')}
        placeholderTextColor={colors.muted}
        value={email}
        onChangeText={setEmail}
        keyboardType="email-address"
        autoCapitalize="none"
        autoCorrect={false}
        textContentType="username"
      />
      <TextInput
        testID={ids.loginPasswordInput}
        style={styles.input}
        {...inputFits}
        placeholder={t('login.password')}
        placeholderTextColor={colors.muted}
        value={password}
        onChangeText={setPassword}
        secureTextEntry
        textContentType="password"
        onSubmitEditing={submit}
      />

      {error && <ErrorText testID={ids.loginErrorText}>{error}</ErrorText>}

      <Button testID={ids.loginSubmitButton} title={t('login.signIn')} onPress={submit} />
    </Screen>
  );
}
