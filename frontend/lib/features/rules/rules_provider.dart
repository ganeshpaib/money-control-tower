import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'rules_repository.dart';

final rulesRepositoryProvider =
    Provider((_) => RulesRepository());

final rulesProvider =
    FutureProvider<List<Map<String, dynamic>>>((ref) {
  return ref.read(rulesRepositoryProvider).listRules();
});
