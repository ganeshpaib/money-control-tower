import 'package:dio/dio.dart';
import 'package:money_control_tower/core/network/api_client.dart';

class UploadRepository {
  Future<Map<String, dynamic>> uploadPdf(
      String fileName, List<int> bytes) async {
    final formData = FormData.fromMap({
      'file': MultipartFile.fromBytes(bytes, filename: fileName),
    });
    final response =
        await apiClient.postFormData('/statements/upload', formData);
    return response.data as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> listUploads() async {
    final response = await apiClient.get('/statements/uploads');
    return (response.data as List).cast<Map<String, dynamic>>();
  }
}
