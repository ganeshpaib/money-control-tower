import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'upload_repository.dart';

final uploadRepositoryProvider = Provider((_) => UploadRepository());

class UploadNotifier
    extends StateNotifier<AsyncValue<Map<String, dynamic>?>> {
  final UploadRepository _repo;

  UploadNotifier(this._repo) : super(const AsyncData(null));

  Future<void> upload(String fileName, List<int> bytes) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(
        () => _repo.uploadPdf(fileName, bytes));
  }

  void reset() => state = const AsyncData(null);
}

final uploadProvider = StateNotifierProvider<UploadNotifier,
    AsyncValue<Map<String, dynamic>?>>(
  (ref) => UploadNotifier(ref.read(uploadRepositoryProvider)),
);

final uploadsListProvider =
    FutureProvider<List<Map<String, dynamic>>>((ref) {
  return ref.read(uploadRepositoryProvider).listUploads();
});
