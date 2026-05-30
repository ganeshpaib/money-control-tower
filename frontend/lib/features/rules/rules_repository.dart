import 'package:money_control_tower/core/network/api_client.dart';

class RulesRepository {
  Future<List<Map<String, dynamic>>> listRules() async {
    final response = await apiClient.get('/rules');
    return (response.data as List).cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>> createRule({
    required String matchField,
    required String matchValue,
    required String categoryId,
    String? ruleName,
    int priority = 100,
  }) async {
    final response = await apiClient.post('/rules', data: {
      'match_field': matchField,
      'match_value': matchValue,
      'category_id': categoryId,
      if (ruleName != null) 'rule_name': ruleName,
      'priority': priority,
    });
    return response.data as Map<String, dynamic>;
  }

  Future<void> toggleRule(String id, bool isActive) async {
    await apiClient.patch('/rules/$id', data: {'is_active': isActive});
  }

  Future<void> deleteRule(String id) async {
    await apiClient.delete('/rules/$id');
  }
}
