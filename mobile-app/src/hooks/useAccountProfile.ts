import { useCallback, useEffect, useRef, useState } from 'react';
import { useFocusEffect } from '@react-navigation/native';
import { getAuthEpoch, getCurrentUser, subscribeAuthUser } from '../services/authState';
import { fetchUserProfile, UserProfile } from '../services/usersService';
import { withDeadline } from '../utils/deadline';
const context = () => `${getCurrentUser()?.id ?? ''}:${getAuthEpoch()}`;
export default function useAccountProfile() {
  const [key, setKey] = useState(context);
  const run = useRef(0);
  const [state, setState] = useState<{ key: string; value: UserProfile | null; loading: boolean; error: string | null }>({ key, value: null, loading: true, error: null });
  useEffect(() => subscribeAuthUser(() => { run.current++; setKey(context()); }), []);
  const [revision, setRevision] = useState(0);
  const retry = useCallback(() => setRevision(n => n + 1), []);
  useFocusEffect(useCallback(() => {
    void revision; // An explicit retry starts a new focus load.
    const request = ++run.current, controller = new AbortController(), uid = getCurrentUser()?.id;
    const current = () => request === run.current && key === context();
    setState(previous => ({ key, value: previous.key === key ? previous.value : null, loading: true, error: null }));
    void withDeadline(async () => {
      if (!uid) throw new Error('Sign in to load your profile.');
      const value = await fetchUserProfile(uid);
      if (!value) throw new Error('Your profile is unavailable. Retry or contact support.');
      return value;
    }, 15000, 'Profile loading timed out. Try again.', controller.signal).then(value => {
      if (current()) setState({ key, value, loading: false, error: null });
    }).catch(() => {
      if (current()) setState(previous => ({ ...previous, loading: false, error: 'Could not load your profile. Retry before editing.' }));
    });
    return () => { run.current++; controller.abort(); };
  }, [key, revision]));
  return state.key === context() ? { ...state, retry } : { key: context(), value: null, loading: true, error: null, retry };
}
